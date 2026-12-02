"""Live Hybrid-Database Dashboard (MySQL 8.0 + MongoDB 9.0) for Online Food Ordering System."""

from __future__ import annotations

import os
from flask import Flask, jsonify, render_template, request
import pymysql
import pymysql.cursors
from pymongo import MongoClient

app = Flask(__name__)

MYSQL_CFG = {
    "host": os.environ.get("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.environ.get("MYSQL_PORT", "3307")),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", ""),
    "database": os.environ.get("MYSQL_DB", "food_ordering_db"),
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://127.0.0.1:27017/")
MONGO_DB = os.environ.get("MONGO_DB", "food_ordering_nosql")

_mongo_client: MongoClient | None = None


def get_mysql_conn():
    return pymysql.connect(**MYSQL_CFG)


def get_mongo_coll():
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = MongoClient(MONGO_URI)
    return _mongo_client[MONGO_DB]["menu_details"]


@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/api/overview")
def api_overview():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    (SELECT COUNT(*) FROM RESTAURANT WHERE is_active = 1) AS active_restaurants,
                    (SELECT COUNT(*) FROM FOOD_ITEM WHERE is_available = 1) AS available_items,
                    (SELECT COUNT(*) FROM CUSTOMER WHERE is_active = 1) AS active_customers,
                    COUNT(*) AS total_orders,
                    SUM(CASE WHEN order_status = 'DELIVERED' THEN 1 ELSE 0 END) AS delivered_orders,
                    ROUND(SUM(CASE WHEN order_status <> 'CANCELLED' THEN total_amount ELSE 0 END), 2) AS gross_revenue,
                    ROUND(AVG(CASE WHEN order_status <> 'CANCELLED' THEN total_amount END), 2) AS avg_order_value
                FROM ORDERS
            """)
            kpis = cur.fetchone()

            cur.execute("""
                SELECT
                    RANK() OVER (ORDER BY gross_revenue DESC) AS revenue_rank,
                    restaurant_id, restaurant_name, cuisine_type, city, rating,
                    total_orders, delivered_orders, cancelled_orders,
                    gross_revenue, avg_order_value
                FROM v_restaurant_sales_summary
                ORDER BY gross_revenue DESC
                LIMIT 15
            """)
            top_restaurants = cur.fetchall()

            cur.execute("""
                SELECT
                    DATE_FORMAT(order_date, '%Y-%m') AS order_month,
                    COUNT(*) AS orders_count,
                    ROUND(SUM(total_amount), 2) AS monthly_revenue
                FROM ORDERS
                WHERE order_status <> 'CANCELLED'
                GROUP BY DATE_FORMAT(order_date, '%Y-%m')
                ORDER BY order_month
            """)
            monthly_sales = cur.fetchall()

            cur.execute("""
                SELECT order_status, COUNT(*) AS cnt
                FROM ORDERS
                GROUP BY order_status
                ORDER BY cnt DESC
            """)
            order_statuses = cur.fetchall()

            cur.execute("""
                SELECT payment_method, COUNT(*) AS cnt,
                       ROUND(SUM(CASE WHEN payment_status = 'COMPLETED' THEN amount_paid ELSE 0 END), 2) AS volume
                FROM PAYMENT
                GROUP BY payment_method
                ORDER BY volume DESC
            """)
            payments = cur.fetchall()

            cur.execute("""
                SELECT
                    fi.food_item_id, fi.item_name, r.restaurant_name, c.category_name,
                    SUM(oi.quantity) AS units_sold,
                    ROUND(SUM(oi.line_total), 2) AS revenue
                FROM ORDER_ITEM oi
                JOIN ORDERS o ON oi.order_id = o.order_id
                JOIN FOOD_ITEM fi ON oi.food_item_id = fi.food_item_id
                JOIN RESTAURANT r ON fi.restaurant_id = r.restaurant_id
                JOIN CATEGORY c ON fi.category_id = c.category_id
                WHERE o.order_status <> 'CANCELLED'
                GROUP BY fi.food_item_id, fi.item_name, r.restaurant_name, c.category_name
                ORDER BY revenue DESC
                LIMIT 10
            """)
            top_dishes = cur.fetchall()

            cur.execute("SELECT DISTINCT city FROM RESTAURANT ORDER BY city")
            cities = [row["city"] for row in cur.fetchall()]
            cur.execute("SELECT DISTINCT cuisine_type FROM RESTAURANT ORDER BY cuisine_type")
            cuisines = [row["cuisine_type"] for row in cur.fetchall()]
    finally:
        conn.close()

    coll = get_mongo_coll()
    mongo_docs_count = coll.count_documents({})
    dietary_summary = list(coll.aggregate([
        {"$unwind": "$dietary_tags"},
        {"$group": {"_id": "$dietary_tags", "count": {"$sum": 1}, "avg_cal": {"$avg": "$nutrition.calories"}}},
        {"$sort": {"count": -1}},
        {"$project": {"_id": 0, "tag": "$_id", "count": 1, "avg_cal": {"$round": ["$avg_cal", 0]}}},
    ]))

    # Convert Decimal values to float for JSON serialization
    for k, v in list(kpis.items()):
        if hasattr(v, "as_tuple"):
            kpis[k] = float(v)
    kpis["mongo_docs"] = mongo_docs_count

    for row in top_restaurants:
        row["rating"] = float(row["rating"])
        row["gross_revenue"] = float(row["gross_revenue"])
        row["avg_order_value"] = float(row["avg_order_value"])
        row["delivered_orders"] = int(row["delivered_orders"])
        row["cancelled_orders"] = int(row["cancelled_orders"])

    for row in monthly_sales:
        row["monthly_revenue"] = float(row["monthly_revenue"])

    for row in payments:
        row["volume"] = float(row["volume"])

    for row in top_dishes:
        row["units_sold"] = int(row["units_sold"])
        row["revenue"] = float(row["revenue"])

    return jsonify({
        "kpis": kpis,
        "top_restaurants": top_restaurants,
        "monthly_sales": monthly_sales,
        "order_statuses": order_statuses,
        "payments": payments,
        "top_dishes": top_dishes,
        "dietary_summary": dietary_summary,
        "filters": {"cities": cities, "cuisines": cuisines},
    })


@app.route("/api/search")
def api_search():
    q = (request.args.get("q") or "").strip()
    city = (request.args.get("city") or "").strip()
    cuisine = (request.args.get("cuisine") or "").strip()
    max_price = request.args.get("max_price", type=float)
    veg_only = request.args.get("veg_only") == "1"
    dietary_tag = (request.args.get("dietary_tag") or "").strip()
    exclude_allergen = (request.args.get("exclude_allergen") or "").strip()
    spice_level = (request.args.get("spice_level") or "").strip()

    # Step 1: Filter MongoDB rich metadata if NoSQL criteria are supplied
    coll = get_mongo_coll()
    mongo_filter: dict = {}
    if dietary_tag:
        mongo_filter["dietary_tags"] = dietary_tag
    if exclude_allergen:
        mongo_filter["allergens"] = {"$ne": exclude_allergen}
    if spice_level:
        mongo_filter["spice_level"] = spice_level

    allowed_ids: list[int] | None = None
    if mongo_filter:
        matched_docs = list(coll.find(mongo_filter, {"_id": 0, "food_item_id": 1}).limit(500))
        allowed_ids = [d["food_item_id"] for d in matched_docs]
        if not allowed_ids:
            return jsonify({"items": [], "total_matched": 0})

    # Step 2: Query MySQL relational catalog using indexed filters
    where_clauses = ["fi.is_available = 1", "r.is_active = 1"]
    params: list = []

    if q:
        if len(q) >= 3 and q.replace(" ", "").isalnum():
            terms = " ".join(f"+{tok}*" for tok in q.split() if tok)
            where_clauses.append("MATCH(fi.item_name, fi.description) AGAINST(%s IN BOOLEAN MODE)")
            params.append(terms)
        else:
            where_clauses.append("(fi.item_name LIKE %s OR fi.description LIKE %s)")
            like_val = f"%{q}%"
            params.extend([like_val, like_val])
    if city:
        where_clauses.append("r.city = %s")
        params.append(city)
    if cuisine:
        where_clauses.append("r.cuisine_type = %s")
        params.append(cuisine)
    if max_price is not None:
        where_clauses.append("fi.price <= %s")
        params.append(max_price)
    if veg_only:
        where_clauses.append("fi.is_veg = 1")
    if allowed_ids is not None:
        placeholders = ",".join(["%s"] * len(allowed_ids))
        where_clauses.append(f"fi.food_item_id IN ({placeholders})")
        params.extend(allowed_ids)

    sql = f"""
        SELECT
            fi.food_item_id, fi.item_name, fi.description, fi.price, fi.is_veg,
            r.restaurant_id, r.restaurant_name, r.cuisine_type, r.city, r.rating, r.avg_prep_mins,
            c.category_name
        FROM FOOD_ITEM fi
        JOIN RESTAURANT r ON fi.restaurant_id = r.restaurant_id
        JOIN CATEGORY c   ON fi.category_id = c.category_id
        WHERE {' AND '.join(where_clauses)}
        ORDER BY r.rating DESC, fi.price ASC
        LIMIT 24
    """

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
    finally:
        conn.close()

    if not rows:
        return jsonify({"items": [], "total_matched": 0})

    # Step 3: Enrich relational results with semi-structured MongoDB documents
    fids = [r["food_item_id"] for r in rows]
    mongo_docs = {
        d["food_item_id"]: d
        for d in coll.find({"food_item_id": {"$in": fids}}, {"_id": 0})
    }

    enriched = []
    for r in rows:
        doc = mongo_docs.get(r["food_item_id"], {})
        enriched.append({
            "food_item_id": r["food_item_id"],
            "item_name": r["item_name"],
            "description": r["description"],
            "price": float(r["price"]),
            "is_veg": bool(r["is_veg"]),
            "restaurant_id": r["restaurant_id"],
            "restaurant_name": r["restaurant_name"],
            "cuisine_type": r["cuisine_type"],
            "city": r["city"],
            "rating": float(r["rating"]),
            "category_name": r["category_name"],
            "nutrition": doc.get("nutrition", {}),
            "allergens": doc.get("allergens", []),
            "dietary_tags": doc.get("dietary_tags", []),
            "spice_level": doc.get("spice_level", "none"),
            "ingredients": doc.get("ingredients", []),
            "customizations": doc.get("customizations", []),
            "prep_notes": doc.get("prep_notes", ""),
            "is_chef_special": doc.get("is_chef_special", False),
        })

    return jsonify({"items": enriched, "total_matched": len(enriched)})


@app.route("/api/recent-orders")
def api_recent_orders():
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    o.order_id,
                    DATE_FORMAT(o.order_date, '%Y-%m-%d %H:%i') AS order_time,
                    c.full_name AS customer_name,
                    r.restaurant_name,
                    r.city,
                    o.order_status,
                    o.total_amount,
                    p.payment_method,
                    p.payment_status,
                    d.partner_name,
                    d.delivery_status,
                    d.distance_km
                FROM ORDERS o
                JOIN CUSTOMER c ON o.customer_id = c.customer_id
                JOIN RESTAURANT r ON o.restaurant_id = r.restaurant_id
                JOIN PAYMENT p ON o.order_id = p.order_id
                JOIN DELIVERY d ON o.order_id = d.order_id
                ORDER BY o.order_date DESC
                LIMIT 12
            """)
            orders = cur.fetchall()
            for o in orders:
                o["total_amount"] = float(o["total_amount"])
                o["distance_km"] = float(o["distance_km"])
    finally:
        conn.close()
    return jsonify({"orders": orders})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5055"))
    app.run(host="127.0.0.1", port=port, debug=False)
