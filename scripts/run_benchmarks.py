"""Reproducible Before-vs-After Index Benchmark for MySQL 8.0 and MongoDB 9.0."""

from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

import pymysql
from pymongo import ASCENDING, MongoClient

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "scripts" / "logs" / "benchmark_results.json"

SQL_BENCHMARKS = [
    {
        "id": "B1",
        "name": "Restaurant City + Cuisine + Rating",
        "sql_before": """
            SELECT restaurant_id, restaurant_name, cuisine_type, city, rating, avg_prep_mins
            FROM RESTAURANT
            WHERE city = 'New York' AND cuisine_type = 'Italian' AND is_active = 1 AND rating >= 4.50
            ORDER BY rating DESC
        """,
        "sql_after": """
            SELECT restaurant_id, restaurant_name, cuisine_type, city, rating, avg_prep_mins
            FROM RESTAURANT
            WHERE city = 'New York' AND cuisine_type = 'Italian' AND is_active = 1 AND rating >= 4.50
            ORDER BY rating DESC
        """,
    },
    {
        "id": "B2",
        "name": "Veg Food Items Price Filter (Top 25)",
        "sql_before": """
            SELECT food_item_id, restaurant_id, item_name, price, is_veg
            FROM FOOD_ITEM
            WHERE is_available = 1 AND is_veg = 1 AND price BETWEEN 12.00 AND 13.50
            ORDER BY price ASC
            LIMIT 25
        """,
        "sql_after": """
            SELECT food_item_id, restaurant_id, item_name, price, is_veg
            FROM FOOD_ITEM
            WHERE is_available = 1 AND is_veg = 1 AND price BETWEEN 12.00 AND 13.50
            ORDER BY price ASC
            LIMIT 25
        """,
    },
    {
        "id": "B3",
        "name": "Food Keyword Search ('Truffle')",
        "sql_before": """
            SELECT food_item_id, restaurant_id, item_name, price
            FROM FOOD_ITEM
            WHERE is_available = 1 AND (item_name LIKE '%Truffle%' OR description LIKE '%Truffle%')
            ORDER BY price ASC
        """,
        "sql_after": """
            SELECT food_item_id, restaurant_id, item_name, price
            FROM FOOD_ITEM
            WHERE MATCH(item_name, description) AGAINST('+Truffle' IN BOOLEAN MODE)
              AND is_available = 1
            ORDER BY price ASC
        """,
    },
    {
        "id": "B4",
        "name": "Q4 Delivered Orders Revenue Aggregation",
        "sql_before": """
            SELECT restaurant_id, COUNT(*) AS order_cnt, ROUND(SUM(total_amount), 2) AS revenue
            FROM ORDERS
            WHERE order_status = 'DELIVERED'
              AND order_date BETWEEN '2026-09-01 00:00:00' AND '2026-11-30 23:59:59'
            GROUP BY restaurant_id
            ORDER BY revenue DESC
            LIMIT 10
        """,
        "sql_after": """
            SELECT restaurant_id, COUNT(*) AS order_cnt, ROUND(SUM(total_amount), 2) AS revenue
            FROM ORDERS
            WHERE order_status = 'DELIVERED'
              AND order_date BETWEEN '2026-09-01 00:00:00' AND '2026-11-30 23:59:59'
            GROUP BY restaurant_id
            ORDER BY revenue DESC
            LIMIT 10
        """,
    },
]


def drop_mysql_secondary_indexes(cur) -> None:
    drops = [
        ("RESTAURANT", "idx_rest_city_cuisine_active_rating"),
        ("FOOD_ITEM", "idx_food_avail_veg_price"),
        ("FOOD_ITEM", "ft_food_name_desc"),
        ("ORDERS", "idx_orders_status_date_rest_amt"),
    ]
    for tbl, idx in drops:
        cur.execute(
            "SELECT COUNT(*) FROM information_schema.statistics "
            "WHERE table_schema='food_ordering_db' AND table_name=%s AND index_name=%s",
            (tbl, idx),
        )
        if cur.fetchone()[0] > 0:
            cur.execute(f"DROP INDEX {idx} ON {tbl}")


def create_mysql_secondary_indexes(cur) -> None:
    cur.execute("CREATE INDEX idx_rest_city_cuisine_active_rating ON RESTAURANT (city, cuisine_type, is_active, rating)")
    cur.execute("CREATE INDEX idx_food_avail_veg_price ON FOOD_ITEM (is_available, is_veg, price)")
    cur.execute("CREATE FULLTEXT INDEX ft_food_name_desc ON FOOD_ITEM (item_name, description)")
    cur.execute("CREATE INDEX idx_orders_status_date_rest_amt ON ORDERS (order_status, order_date, restaurant_id, total_amount)")
    cur.execute("ANALYZE TABLE RESTAURANT, FOOD_ITEM, ORDERS")
    cur.fetchall()


def time_mysql_query(cur, sql: str, runs: int = 25) -> dict:
    # Warm-up
    cur.execute(sql)
    rows = cur.fetchall()

    cur.execute(f"EXPLAIN ANALYZE {sql}")
    explain_analyze = cur.fetchone()[0]

    cur.execute(f"EXPLAIN FORMAT=JSON {sql}")
    explain_json = json.loads(cur.fetchone()[0])

    times_ms = []
    for _ in range(runs):
        t0 = time.perf_counter()
        cur.execute(sql)
        cur.fetchall()
        times_ms.append((time.perf_counter() - t0) * 1000.0)

    return {
        "median_ms": round(statistics.median(times_ms), 3),
        "mean_ms": round(statistics.mean(times_ms), 3),
        "min_ms": round(min(times_ms), 3),
        "rows_returned": len(rows),
        "explain_analyze": explain_analyze.strip(),
        "query_cost": explain_json.get("query_block", {}).get("cost_info", {}).get("query_cost"),
    }


def extract_mongo_stage(stats: dict) -> str:
    stage = stats.get("executionStages", {})
    if stage.get("stage") in ("FETCH", "PROJECTION_SIMPLE", "PROJECTION_DEFAULT", "SORT") and "inputStage" in stage:
        return stage["inputStage"].get("stage", stage.get("stage", "UNKNOWN"))
    return stage.get("stage", "UNKNOWN")


def time_mongo_query(coll, filt: dict, runs: int = 25) -> dict:
    # Warm-up
    list(coll.find(filt))
    exp = coll.find(filt).explain()
    exec_stats = exp.get("executionStats", {})

    times_ms = []
    n_ret = 0
    for _ in range(runs):
        t0 = time.perf_counter()
        docs = list(coll.find(filt))
        n_ret = len(docs)
        times_ms.append((time.perf_counter() - t0) * 1000.0)

    return {
        "median_ms": round(statistics.median(times_ms), 3),
        "mean_ms": round(statistics.mean(times_ms), 3),
        "stage": extract_mongo_stage(exec_stats),
        "docs_examined": exec_stats.get("totalDocsExamined"),
        "keys_examined": exec_stats.get("totalKeysExamined"),
        "n_returned": n_ret,
    }


def main() -> None:
    conn = pymysql.connect(host="127.0.0.1", port=3307, user="root", database="food_ordering_db", autocommit=True)
    cur = conn.cursor()

    # MySQL BEFORE
    drop_mysql_secondary_indexes(cur)
    cur.execute("ANALYZE TABLE RESTAURANT, FOOD_ITEM, ORDERS")
    cur.fetchall()

    mysql_results = []
    before_map = {}
    for b in SQL_BENCHMARKS:
        before_map[b["id"]] = time_mysql_query(cur, b["sql_before"])

    # MySQL AFTER
    create_mysql_secondary_indexes(cur)
    for b in SQL_BENCHMARKS:
        after_res = time_mysql_query(cur, b["sql_after"])
        bef_res = before_map[b["id"]]
        speedup = round(bef_res["median_ms"] / max(after_res["median_ms"], 0.001), 2)
        mysql_results.append({
            "id": b["id"],
            "name": b["name"],
            "before": bef_res,
            "after": after_res,
            "speedup_x": speedup,
        })

    cur.close()
    conn.close()

    # MongoDB Benchmark
    mclient = MongoClient("mongodb://127.0.0.1:27017/")
    coll = mclient["food_ordering_nosql"]["menu_details"]
    coll.drop_indexes()

    mongo_queries = [
        ("M1", "Lookup by food_item_id", {"food_item_id": 2450}),
        ("M2", "Restaurant + Calories <= 550", {"restaurant_id": 3, "nutrition.calories": {"$lte": 550}}),
        ("M3", "Dietary Tag (keto) + Spice (hot)", {"dietary_tags": "keto", "spice_level": "hot"}),
    ]

    m_before = {}
    for mid, _, filt in mongo_queries:
        m_before[mid] = time_mongo_query(coll, filt)

    coll.create_index([("food_item_id", ASCENDING)], unique=True, name="idx_food_item_id_uniq")
    coll.create_index([("restaurant_id", ASCENDING), ("nutrition.calories", ASCENDING)], name="idx_rest_calories")
    coll.create_index([("dietary_tags", ASCENDING), ("spice_level", ASCENDING)], name="idx_dietary_spice")
    coll.create_index([("allergens", ASCENDING)], name="idx_allergens")

    mongo_results = []
    for mid, mname, filt in mongo_queries:
        aft = time_mongo_query(coll, filt)
        bef = m_before[mid]
        speedup = round(bef["median_ms"] / max(aft["median_ms"], 0.001), 2)
        mongo_results.append({
            "id": mid,
            "name": mname,
            "before": bef,
            "after": aft,
            "speedup_x": speedup,
        })

    mclient.close()

    payload = {"mysql": mysql_results, "mongodb": mongo_results}
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print("=== MYSQL BENCHMARK SUMMARY (25-run median) ===")
    for r in mysql_results:
        print(f"{r['id']} | {r['name']}: BEFORE={r['before']['median_ms']} ms (cost={r['before']['query_cost']}) -> AFTER={r['after']['median_ms']} ms (cost={r['after']['query_cost']}) | Speedup={r['speedup_x']}x")
    print("\n=== MONGODB BENCHMARK SUMMARY (25-run median) ===")
    for r in mongo_results:
        print(f"{r['id']} | {r['name']}: BEFORE={r['before']['median_ms']} ms ({r['before']['stage']}, examined={r['before']['docs_examined']}) -> AFTER={r['after']['median_ms']} ms ({r['after']['stage']}, examined={r['after']['docs_examined']}) | Speedup={r['speedup_x']}x")


if __name__ == "__main__":
    main()
