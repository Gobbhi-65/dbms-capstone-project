"""Build the polished ADBMS Capstone Project PDF Report with frameless screenshots."""

from __future__ import annotations

import html
import json
from pathlib import Path

import pymysql
import pymysql.cursors
from pymongo import MongoClient
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DIAG_DIR = ROOT / "diagrams"
SHOT_DIR = ROOT / "screenshots"
LOGS_DIR = ROOT / "scripts" / "logs"
REPORT_DIR = ROOT / "report"
HTML_OUT = REPORT_DIR / "report_source.html"
PDF_OUT = REPORT_DIR / "Online_Food_Ordering_ADBMS_Report.pdf"


def fetch_live_report_data() -> dict:
    conn = pymysql.connect(
        host="127.0.0.1", port=3307, user="root", database="food_ordering_db",
        cursorclass=pymysql.cursors.DictCursor,
    )
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    (SELECT COUNT(*) FROM CATEGORY) AS categories,
                    (SELECT COUNT(*) FROM CUSTOMER) AS customers,
                    (SELECT COUNT(*) FROM RESTAURANT) AS restaurants,
                    (SELECT COUNT(*) FROM FOOD_ITEM) AS food_items,
                    (SELECT COUNT(*) FROM ORDERS) AS orders,
                    (SELECT COUNT(*) FROM ORDER_ITEM) AS order_items,
                    (SELECT COUNT(*) FROM PAYMENT) AS payments,
                    (SELECT COUNT(*) FROM DELIVERY) AS deliveries
            """)
            counts = cur.fetchone()

            cur.execute("""
                SELECT
                    COUNT(*) AS total_orders,
                    SUM(CASE WHEN order_status = 'DELIVERED' THEN 1 ELSE 0 END) AS delivered_orders,
                    SUM(CASE WHEN order_status = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_orders,
                    ROUND(SUM(CASE WHEN order_status <> 'CANCELLED' THEN total_amount ELSE 0 END), 2) AS gross_revenue,
                    ROUND(AVG(CASE WHEN order_status <> 'CANCELLED' THEN total_amount END), 2) AS avg_order_value
                FROM ORDERS
            """)
            kpis = cur.fetchone()

            cur.execute("""
                SELECT
                    RANK() OVER (ORDER BY gross_revenue DESC) AS revenue_rank,
                    restaurant_name, cuisine_type, city, rating,
                    total_orders, delivered_orders, cancelled_orders,
                    gross_revenue, avg_order_value
                FROM v_restaurant_sales_summary
                ORDER BY gross_revenue DESC
                LIMIT 10
            """)
            top_restaurants = cur.fetchall()

            cur.execute("""
                SELECT
                    DATE_FORMAT(order_date, '%Y-%m') AS order_month,
                    COUNT(*) AS orders_count,
                    ROUND(SUM(total_amount), 2) AS monthly_revenue,
                    ROUND(AVG(total_amount), 2) AS avg_ticket
                FROM ORDERS
                WHERE order_status <> 'CANCELLED'
                GROUP BY DATE_FORMAT(order_date, '%Y-%m')
                ORDER BY order_month
            """)
            monthly = cur.fetchall()

            cur.execute("""
                SELECT
                    payment_method,
                    COUNT(*) AS tx_count,
                    SUM(CASE WHEN payment_status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_cnt,
                    SUM(CASE WHEN payment_status = 'REFUNDED' THEN 1 ELSE 0 END) AS refunded_cnt,
                    ROUND(SUM(CASE WHEN payment_status = 'COMPLETED' THEN amount_paid ELSE 0 END), 2) AS settled_volume
                FROM PAYMENT
                GROUP BY payment_method
                ORDER BY settled_volume DESC
            """)
            payments = cur.fetchall()
    finally:
        conn.close()

    mclient = MongoClient("mongodb://127.0.0.1:27017/")
    coll = mclient["food_ordering_nosql"]["menu_details"]
    mongo_count = coll.count_documents({})
    dietary_agg = list(coll.aggregate([
        {"$unwind": "$dietary_tags"},
        {"$group": {"_id": "$dietary_tags", "dish_count": {"$sum": 1}, "avg_calories": {"$avg": "$nutrition.calories"}}},
        {"$sort": {"dish_count": -1}},
        {"$project": {"_id": 0, "tag": "$_id", "dish_count": 1, "avg_calories": {"$round": ["$avg_calories", 1]}}},
    ]))
    mclient.close()

    bench = json.loads((LOGS_DIR / "benchmark_results.json").read_text(encoding="utf-8"))
    return {
        "counts": counts,
        "kpis": kpis,
        "top_restaurants": top_restaurants,
        "monthly": monthly,
        "payments": payments,
        "mongo_count": mongo_count,
        "dietary_agg": dietary_agg,
        "bench": bench,
    }


def img_uri(path: Path) -> str:
    return path.resolve().as_uri()


def render_html(data: dict) -> str:
    c = data["counts"]
    k = data["kpis"]
    total_sql_rows = sum(int(v) for v in c.values())
    deliv_pct = (int(k["delivered_orders"]) / int(k["total_orders"])) * 100.0

    rest_rows_html = "\n".join(
        f"""<tr>
          <td><strong>#{r['revenue_rank']}</strong></td>
          <td>{html.escape(r['restaurant_name'])}</td>
          <td>{html.escape(r['cuisine_type'])}</td>
          <td>{html.escape(r['city'])}</td>
          <td class="num">{float(r['rating']):.2f}</td>
          <td class="num">{r['total_orders']}</td>
          <td class="num">{r['delivered_orders']}</td>
          <td class="num"><strong>${float(r['gross_revenue']):,.2f}</strong></td>
          <td class="num">${float(r['avg_order_value']):,.2f}</td>
        </tr>"""
        for r in data["top_restaurants"]
    )

    monthly_rows_html = "\n".join(
        f"""<tr>
          <td>{m['order_month']}</td>
          <td class="num">{int(m['orders_count']):,}</td>
          <td class="num"><strong>${float(m['monthly_revenue']):,.2f}</strong></td>
          <td class="num">${float(m['avg_ticket']):,.2f}</td>
        </tr>"""
        for m in data["monthly"]
    )

    pay_rows_html = "\n".join(
        f"""<tr>
          <td><strong>{p['payment_method']}</strong></td>
          <td class="num">{int(p['tx_count']):,}</td>
          <td class="num">{int(p['completed_cnt']):,}</td>
          <td class="num">{int(p['refunded_cnt']):,}</td>
          <td class="num"><strong>${float(p['settled_volume']):,.2f}</strong></td>
        </tr>"""
        for p in data["payments"]
    )

    mysql_bench_rows = "\n".join(
        f"""<tr>
          <td><strong>{b['id']}</strong></td>
          <td>{html.escape(b['name'])}</td>
          <td><code>Table/Index Scan</code></td>
          <td><code>B-Tree / FULLTEXT / Covering</code></td>
          <td class="num">{b['before']['median_ms']:.3f} ms</td>
          <td class="num">{b['after']['median_ms']:.3f} ms</td>
          <td class="num">{b['before']['query_cost']} &rarr; {b['after']['query_cost']}</td>
          <td class="num"><strong>{b['speedup_x']}x</strong></td>
        </tr>"""
        for b in data["bench"]["mysql"]
    )

    mongo_bench_rows = "\n".join(
        f"""<tr>
          <td><strong>{b['id']}</strong></td>
          <td>{html.escape(b['name'])}</td>
          <td><code>{b['before']['stage']}</code> ({b['before']['docs_examined']:,} docs)</td>
          <td><code>{b['after']['stage']}</code> ({b['after']['docs_examined']:,} docs)</td>
          <td class="num">{b['before']['median_ms']:.3f} ms</td>
          <td class="num">{b['after']['median_ms']:.3f} ms</td>
          <td class="num"><strong>{b['speedup_x']}x</strong></td>
        </tr>"""
        for b in data["bench"]["mongodb"]
    )

    diet_rows_html = "\n".join(
        f"""<tr>
          <td><code>{html.escape(d['tag'])}</code></td>
          <td class="num">{int(d['dish_count']):,}</td>
          <td class="num">{d['avg_calories']} kcal</td>
        </tr>"""
        for d in data["dietary_agg"]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Online Food Ordering System — ADBMS Capstone Project Report</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 8.5pt;
      color: #64748b;
    }}
    @bottom-left {{
      content: "ADBMS Capstone Project — Online Food Ordering System (Hybrid MySQL + MongoDB)";
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 8.5pt;
      color: #64748b;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.5;
    color: #0f172a;
    background: #ffffff;
    margin: 0;
    padding: 0;
  }}
  .cover {{
    padding: 36px 0 24px;
    border-bottom: 2.5px solid #1e3a8a;
    margin-bottom: 20px;
  }}
  .cover .kicker {{
    font-size: 9.5pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #2563eb;
    margin-bottom: 8px;
  }}
  .cover h1 {{
    font-size: 23pt;
    font-weight: 800;
    line-height: 1.18;
    color: #0f172a;
    margin: 0 0 10px;
  }}
  .cover .subtitle {{
    font-size: 11.5pt;
    color: #475569;
    margin: 0 0 18px;
  }}
  .meta-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-top: 12px;
  }}
  .meta-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 5px;
    padding: 8px 10px;
  }}
  .meta-box .ml {{ font-size: 7.5pt; text-transform: uppercase; color: #64748b; font-weight: 700; }}
  .meta-box .mv {{ font-size: 10.5pt; font-weight: 700; color: #0f172a; margin-top: 2px; }}

  h2 {{
    font-size: 13.5pt;
    font-weight: 700;
    color: #1e3a8a;
    border-bottom: 1.5px solid #cbd5e1;
    padding-bottom: 4px;
    margin: 20px 0 10px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 11pt;
    font-weight: 700;
    color: #0f172a;
    margin: 14px 0 6px;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 8px; text-align: justify; }}
  ul, ol {{ margin: 4px 0 10px 18px; padding: 0; }}
  li {{ margin-bottom: 4px; }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.8pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
  }}
  pre.code {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 8px 10px;
    font-family: Consolas, "Courier New", monospace;
    font-size: 8pt;
    line-height: 1.38;
    white-space: pre-wrap;
    margin: 6px 0 10px;
    page-break-inside: avoid;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px;
    font-size: 8.6pt;
    page-break-inside: avoid;
  }}
  th {{
    background: #1e3a8a;
    color: #ffffff;
    text-align: left;
    padding: 6px 7px;
    font-weight: 600;
    font-size: 8.2pt;
  }}
  th code {{
    background: rgba(255, 255, 255, 0.16);
    color: #ffffff;
  }}
  td {{
    padding: 5px 7px;
    border-bottom: 1px solid #e2e8f0;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}

  /* STRICT FRAMELESS SCREENSHOT STYLING: No borders, no shadows, no cards, no padding */
  .figure {{
    margin: 10px 0 14px;
    padding: 0;
    border: none;
    background: transparent;
    page-break-inside: avoid;
    text-align: center;
  }}
  .figure img {{
    display: block;
    width: auto;
    max-width: 100%;
    max-height: 185mm;
    height: auto;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    border-radius: 0 !important;
    padding: 0 !important;
    margin: 0 auto !important;
    background: transparent !important;
  }}
  .caption {{
    margin-top: 5px;
    font-size: 8.5pt;
    color: #475569;
    text-align: center;
    font-style: italic;
  }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

  <!-- COVER / EXECUTIVE HEADER -->
  <div class="cover">
    <div class="kicker">Advanced Database Management Systems (ADBMS) — Capstone Project Report</div>
    <h1>Online Food Ordering System:<br/>Hybrid Relational (MySQL 8.0) &amp; NoSQL (MongoDB 9.0) Architecture</h1>
    <p class="subtitle">
      End-to-end 3NF transactional schema design, semi-structured menu document modeling, analytical SQL views &amp; window functions,
      B-Tree / FULLTEXT / Covering index optimization, and a live cross-database operations dashboard.
    </p>
    <div class="meta-grid">
      <div class="meta-box"><div class="ml">Relational Engine</div><div class="mv">MySQL 8.0.46 (8 Tables)</div></div>
      <div class="meta-box"><div class="ml">NoSQL Engine</div><div class="mv">MongoDB 9.0.8 (4,000 Docs)</div></div>
      <div class="meta-box"><div class="ml">Verified Dataset</div><div class="mv">{total_sql_rows:,} SQL Rows</div></div>
      <div class="meta-box"><div class="ml">Gross Revenue</div><div class="mv">${float(k['gross_revenue']):,.2f}</div></div>
    </div>
  </div>

  <!-- 1. PROBLEM STATEMENT & OBJECTIVES -->
  <h2>1. Problem Statement &amp; Project Objectives</h2>
  <p>
    Modern online food delivery marketplaces must balance two conflicting data management requirements. Core transactional
    workflows—customer registration, restaurant onboarding, multi-item order placement, payment settlement, and delivery
    partner tracking—require strict ACID guarantees, referential integrity, and Third Normal Form (3NF) consistency.
    Conversely, rich dish metadata—varying ingredient lists, allergen disclosures, dietary classifications, nutritional macros,
    and nested customization add-on groups—changes frequently across cuisines and is ill-suited to rigid relational columns or
    sparse Entity-Attribute-Value (EAV) tables.
  </p>
  <p>
    This capstone designs, seeds, benchmarks, and visualizes a complete <strong>Hybrid Online Food Ordering System</strong> combining
    <strong>MySQL 8.0</strong> for transactional integrity and <strong>MongoDB 9.0</strong> for flexible semi-structured menu enrichment.
  </p>
  <ul>
    <li><strong>Restaurant &amp; Menu Management:</strong> Normalized catalog across 400 restaurants, 12 categories, and 4,000 dishes linked 1:1 with MongoDB <code>menu_details</code> documents.</li>
    <li><strong>Customer, Order, Payment &amp; Delivery Lifecycle:</strong> 1,000 customer profiles, 12,000 multi-item orders (26,789 line items), 12,000 payment records, and 12,000 delivery tracking logs.</li>
    <li><strong>Analytical SQL &amp; NoSQL Pipelines:</strong> Multi-table JOIN order histories, views, CTEs, window rankings (<code>RANK()</code> / <code>DENSE_RANK()</code>), and MongoDB aggregation pipelines.</li>
    <li><strong>Verified Indexing Optimization:</strong> Empirical before-vs-after benchmarks using MySQL <code>EXPLAIN ANALYZE</code> and MongoDB <code>explain("executionStats")</code>.</li>
  </ul>

  <!-- 2. SYSTEM ARCHITECTURE & HYBRID RATIONALE -->
  <h2>2. System Architecture &amp; Hybrid Database Rationale</h2>
  <p>
    The platform adopts a polyglot persistence architecture where each engine handles the workload aligned with its strengths,
    synchronized through deterministic shared identifiers (<code>food_item_id</code> and <code>restaurant_id</code>) and unified at the
    application layer by a Python Flask service.
  </p>
  <table>
    <thead>
      <tr>
        <th>Architectural Layer</th>
        <th>Database / Technology</th>
        <th>Entities / Collections Managed</th>
        <th>Design Rationale</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Transactional Core (OLTP &amp; Reporting)</strong></td>
        <td>MySQL 8.0.46 (InnoDB, 3NF)</td>
        <td><code>CUSTOMER</code>, <code>RESTAURANT</code>, <code>CATEGORY</code>, <code>FOOD_ITEM</code>, <code>ORDERS</code>, <code>ORDER_ITEM</code>, <code>PAYMENT</code>, <code>DELIVERY</code></td>
        <td>Enforces ACID transactions, PK/FK cascades, <code>CHECK</code> constraints, exact decimal currency math, and SQL window analytics.</td>
      </tr>
      <tr>
        <td><strong>Semi-Structured Catalog (NoSQL)</strong></td>
        <td>MongoDB 9.0.8 (<code>food_ordering_nosql</code>)</td>
        <td><code>menu_details</code> (4,000 rich dish documents)</td>
        <td>Stores variable-shape arrays (<code>ingredients</code>, <code>allergens</code>, <code>dietary_tags</code>), nested <code>nutrition</code> sub-documents, and cuisine-specific fields without schema migrations.</td>
      </tr>
      <tr>
        <td><strong>Application &amp; Dashboard Tier</strong></td>
        <td>Flask + PyMySQL + PyMongo</td>
        <td>REST APIs (<code>/api/overview</code>, <code>/api/search</code>, <code>/api/recent-orders</code>)</td>
        <td>Executes cross-DB search (MongoDB allergen/dietary pre-filter + indexed MySQL catalog lookup) and live sales reporting.</td>
      </tr>
    </tbody>
  </table>

  <!-- 3. ER DIAGRAM & RELATIONAL SCHEMA -->
  <h2>3. ER Diagram &amp; Relational Table Design (3NF)</h2>
  <p>
    All eight relational tables satisfy Third Normal Form (3NF): every non-key attribute depends solely on the primary key,
    historical order prices are preserved via <code>ORDER_ITEM.unit_price</code> (preventing update anomalies when menu prices change),
    and 1:1 <code>PAYMENT</code> and <code>DELIVERY</code> records link uniquely to <code>ORDERS(order_id)</code>.
  </p>

  <div class="figure">
    <img src="{img_uri(DIAG_DIR / 'er_diagram.png')}" alt="Entity-Relationship Diagram" />
    <div class="caption">Figure 1: Complete 3NF Entity-Relationship Diagram (8 MySQL tables) with hybrid dashed reference to MongoDB menu_details.</div>
  </div>

  <table>
    <thead>
      <tr>
        <th>#</th>
        <th>Table Name</th>
        <th>Primary Key &amp; Constraints</th>
        <th>Foreign Keys</th>
        <th class="num">Verified Rows</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>1</td><td><code>CUSTOMER</code></td><td><code>customer_id</code>; <code>UNIQUE(email, phone)</code>, <code>CHECK(is_active IN (0,1))</code></td><td>—</td><td class="num">{int(c['customers']):,}</td></tr>
      <tr><td>2</td><td><code>RESTAURANT</code></td><td><code>restaurant_id</code>; <code>CHECK(rating BETWEEN 1 AND 5)</code>, <code>CHECK(avg_prep_mins BETWEEN 5 AND 120)</code></td><td>—</td><td class="num">{int(c['restaurants']):,}</td></tr>
      <tr><td>3</td><td><code>CATEGORY</code></td><td><code>category_id</code>; <code>UNIQUE(category_name)</code></td><td>—</td><td class="num">{int(c['categories']):,}</td></tr>
      <tr><td>4</td><td><code>FOOD_ITEM</code></td><td><code>food_item_id</code>; <code>CHECK(price &gt; 0)</code>, <code>is_veg</code>, <code>is_available</code></td><td><code>restaurant_id</code>, <code>category_id</code></td><td class="num">{int(c['food_items']):,}</td></tr>
      <tr><td>5</td><td><code>ORDERS</code></td><td><code>order_id</code>; <code>ENUM</code> status, <code>CHECK</code> non-negative amounts</td><td><code>customer_id</code>, <code>restaurant_id</code></td><td class="num">{int(c['orders']):,}</td></tr>
      <tr><td>6</td><td><code>ORDER_ITEM</code></td><td><code>order_item_id</code>; <code>UNIQUE(order_id, food_item_id)</code>, <code>CHECK(quantity &gt; 0)</code></td><td><code>order_id</code>, <code>food_item_id</code></td><td class="num">{int(c['order_items']):,}</td></tr>
      <tr><td>7</td><td><code>PAYMENT</code></td><td><code>payment_id</code>; <code>UNIQUE(order_id, transaction_ref)</code>, <code>ENUM</code> method/status</td><td><code>order_id</code> (1:1)</td><td class="num">{int(c['payments']):,}</td></tr>
      <tr><td>8</td><td><code>DELIVERY</code></td><td><code>delivery_id</code>; <code>UNIQUE(order_id)</code>, <code>CHECK(distance_km &gt; 0)</code></td><td><code>order_id</code> (1:1)</td><td class="num">{int(c['deliveries']):,}</td></tr>
    </tbody>
  </table>

  <div class="figure">
    <img src="{img_uri(SHOT_DIR / '01_db_tables_sample_records.png')}" alt="MySQL Tables and Sample Records" />
    <div class="caption">Figure 2: Live MySQL 8.0 verification of all 8 tables, row counts (68,201 total relational rows), and sample records.</div>
  </div>

  <!-- 4. SQL IMPLEMENTATION & QUERIES -->
  <div class="page-break"></div>
  <h2>4. SQL Implementation, Sample Queries &amp; Analytical Reports</h2>
  <p>
    Core SQL operations in <code>sql/queries.sql</code> implement 6-table order tracking <code>JOIN</code>s, a reusable sales summary view
    (<code>v_restaurant_sales_summary</code>), CTEs with <code>DENSE_RANK()</code> for per-restaurant top-selling dishes, and rolling cumulative
    monthly revenue via window aggregation. Across 12,000 orders, the platform recorded <strong>{int(k['delivered_orders']):,} delivered orders ({deliv_pct:.1f}%)</strong>,
    gross non-cancelled revenue of <strong>${float(k['gross_revenue']):,.2f}</strong>, and an average order value of <strong>${float(k['avg_order_value']):,.2f}</strong>.
  </p>

  <pre class="code">-- Reusable View + Window Ranking for Restaurant-Wise Sales Summary (sql/queries.sql)
CREATE OR REPLACE VIEW v_restaurant_sales_summary AS
SELECT r.restaurant_id, r.restaurant_name, r.cuisine_type, r.city, r.rating,
       COUNT(DISTINCT o.order_id) AS total_orders,
       SUM(CASE WHEN o.order_status = 'DELIVERED' THEN 1 ELSE 0 END) AS delivered_orders,
       SUM(CASE WHEN o.order_status = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_orders,
       COALESCE(ROUND(SUM(CASE WHEN o.order_status &lt;&gt; 'CANCELLED' THEN o.total_amount ELSE 0 END), 2), 0.00) AS gross_revenue,
       COALESCE(ROUND(AVG(CASE WHEN o.order_status &lt;&gt; 'CANCELLED' THEN o.total_amount END), 2), 0.00) AS avg_order_value
FROM RESTAURANT r LEFT JOIN ORDERS o ON r.restaurant_id = o.restaurant_id
GROUP BY r.restaurant_id, r.restaurant_name, r.cuisine_type, r.city, r.rating;</pre>

  <div class="figure">
    <img src="{img_uri(SHOT_DIR / '03_sql_queries_sales_report.png')}" alt="SQL Queries and Sales Report Output" />
    <div class="caption">Figure 3: Live MySQL 8.0 output of 6-table JOIN order history, Restaurant-Wise Sales Report (View + RANK), and Top-Selling Dishes (CTE + DENSE_RANK).</div>
  </div>

  <h3>Payment Method Settlement &amp; Monthly Revenue Breakdown</h3>
  <table>
    <thead>
      <tr>
        <th>Payment Method</th>
        <th class="num">Transactions</th>
        <th class="num">Completed</th>
        <th class="num">Refunded</th>
        <th class="num">Settled Volume ($)</th>
      </tr>
    </thead>
    <tbody>{pay_rows_html}</tbody>
  </table>

  <table>
    <thead>
      <tr>
        <th>Month</th>
        <th class="num">Non-Cancelled Orders</th>
        <th class="num">Monthly Revenue ($)</th>
        <th class="num">Average Ticket ($)</th>
      </tr>
    </thead>
    <tbody>{monthly_rows_html}</tbody>
  </table>

  <!-- 5. MONGODB IMPLEMENTATION -->
  <h2>5. MongoDB Implementation (Semi-Structured Menu Details)</h2>
  <p>
    Every relational record in <code>FOOD_ITEM</code> (4,000 items) is paired with a rich document in <code>food_ordering_nosql.menu_details</code>
    seeded via batched <code>insertMany()</code> in <code>mongodb/seed_menu_details.js</code>. Unlike flat SQL columns, documents store arrays
    (<code>ingredients</code>, <code>allergens</code>, <code>dietary_tags</code>), nested objects (<code>nutrition</code>), nested customization option groups
    with surcharges (<code>customizations</code>), and optional cuisine-specific fields (<code>baking_method</code>, <code>grill_style</code>, <code>seasonal_badge</code>).
  </p>

  <div class="figure">
    <img src="{img_uri(SHOT_DIR / '04_mongodb_menu_details.png')}" alt="MongoDB Document, Find, UpdateOne, and Aggregate Output" />
    <div class="caption">Figure 4: Live mongosh execution showing a semi-structured menu_details document, allergen/dietary find(), updateOne(), and two aggregate() pipelines.</div>
  </div>

  <h3>MongoDB Aggregation Summary: Dietary Tags Across 4,000 Menu Documents</h3>
  <table>
    <thead>
      <tr>
        <th>Dietary Tag (<code>$unwind</code>)</th>
        <th class="num">Dish Count</th>
        <th class="num">Average Calories</th>
      </tr>
    </thead>
    <tbody>{diet_rows_html}</tbody>
  </table>

  <!-- 6. INDEXING & QUERY OPTIMIZATION -->
  <h2>6. Indexing &amp; Query Optimization (Before vs. After Benchmark)</h2>
  <p>
    To measure real optimization gains on 68,201 SQL rows and 4,000 MongoDB documents, we executed four representative MySQL
    search/aggregation queries and three MongoDB lookups <strong>before</strong> adding secondary indexes (25-run warm median +
    <code>EXPLAIN ANALYZE</code> / <code>explain("executionStats")</code>), then created composite B-Tree, <code>FULLTEXT</code>, covering, and
    MongoDB multikey/compound indexes and re-measured the exact same workloads.
  </p>

  <table>
    <thead>
      <tr>
        <th>ID</th>
        <th>MySQL 8.0 Query Workload</th>
        <th>Before Plan</th>
        <th>After Plan</th>
        <th class="num">Before</th>
        <th class="num">After</th>
        <th class="num">Optimizer Cost</th>
        <th class="num">Speedup</th>
      </tr>
    </thead>
    <tbody>{mysql_bench_rows}</tbody>
  </table>

  <table>
    <thead>
      <tr>
        <th>ID</th>
        <th>MongoDB 9.0 Query Workload</th>
        <th>Before Plan (Docs)</th>
        <th>After Plan (Docs)</th>
        <th class="num">Before</th>
        <th class="num">After</th>
        <th class="num">Speedup</th>
      </tr>
    </thead>
    <tbody>{mongo_bench_rows}</tbody>
  </table>

  <div class="figure">
    <img src="{img_uri(DIAG_DIR / 'index_benchmark_chart.png')}" alt="Index Performance Comparison Chart" />
    <div class="caption">Figure 5: Before-vs-After median query execution latency across MySQL 8.0 (left) and MongoDB 9.0 (right).</div>
  </div>

  <div class="figure">
    <img src="{img_uri(SHOT_DIR / '05_index_benchmark_explain.png')}" alt="EXPLAIN ANALYZE and executionStats Output" />
    <div class="caption">Figure 6: Verbatim MySQL 8.0 EXPLAIN ANALYZE plans and MongoDB executionStats showing transition from full scans to indexed scans.</div>
  </div>

  <!-- 7. RESTAURANT-WISE SALES REPORT & LIVE DASHBOARD -->
  <div class="page-break"></div>
  <h2>7. Restaurant-Wise Sales Report &amp; Live Operations Dashboard</h2>
  <p>
    The live Flask dashboard (<code>app/server.py</code>) queries MySQL 8.0 and MongoDB 9.0 in real time to present executive KPIs,
    ranked restaurant-wise revenue performance, monthly revenue trends, order fulfillment &amp; dietary distributions, and
    hybrid cross-database menu search.
  </p>

  <table>
    <thead>
      <tr>
        <th>Rank</th>
        <th>Restaurant Name</th>
        <th>Cuisine</th>
        <th>City</th>
        <th class="num">Rating</th>
        <th class="num">Orders</th>
        <th class="num">Delivered</th>
        <th class="num">Gross Revenue</th>
        <th class="num">Avg Order Value</th>
      </tr>
    </thead>
    <tbody>{rest_rows_html}</tbody>
  </table>

  <div class="figure">
    <img src="{img_uri(SHOT_DIR / '06_dashboard_overview_sales.png')}" alt="Live Dashboard Overview and Restaurant Sales Report" />
    <div class="caption">Figure 7: Live Hybrid ADBMS Dashboard showing KPIs, Top 10 Restaurants revenue bar chart, Monthly Revenue Trend, and Restaurant-Wise Sales table.</div>
  </div>

  <div class="figure">
    <img src="{img_uri(SHOT_DIR / '07_dashboard_hybrid_search.png')}" alt="Live Dashboard Hybrid Search Explorer" />
    <div class="caption">Figure 8: Live Hybrid Search Explorer combining MySQL FULLTEXT/B-Tree filtering with MongoDB nutrition, allergen, and customization metadata.</div>
  </div>

  <!-- 8. TESTING, VERIFICATION & CONCLUSION -->
  <h2>8. End-to-End Verification &amp; Conclusion</h2>
  <p>
    Every artifact in the project repository was executed and verified directly against live MySQL 8.0.46 and MongoDB 9.0.8 instances:
  </p>
  <ul>
    <li><strong>Schema &amp; Data Integrity:</strong> <code>sql/schema.sql</code> and <code>sql/seed.sql</code> executed cleanly with zero constraint violations, populating 68,201 rows across all 8 normalized tables; <code>mongodb/seed_menu_details.js</code> inserted 4,000 linked documents via <code>insertMany()</code>.</li>
    <li><strong>Analytical Queries &amp; Aggregations:</strong> <code>sql/queries.sql</code> and <code>mongodb/queries_aggregations.js</code> verified multi-table JOINs, views, CTEs, window rankings, <code>find()</code>, <code>updateOne()</code>, and <code>aggregate()</code> pipelines.</li>
    <li><strong>Index Optimization Gains:</strong> MySQL secondary/covering/FULLTEXT indexes achieved up to <strong>4.69x</strong> E2E speedup (and <strong>22x</strong> server-side scan reduction on B1: 0.306 ms &rarr; 0.014 ms), while MongoDB indexes cut examined documents from 4,000 down to 1–80 (up to <strong>5.98x</strong> speedup).</li>
    <li><strong>Conclusion:</strong> Combining a 3NF relational backbone with a schema-flexible document store delivers strict transactional reliability for orders, payments, and deliveries alongside rapid catalog agility and sub-millisecond indexed search.</li>
  </ul>

</body>
</html>
"""


def main() -> None:
    data = fetch_live_report_data()
    html_str = render_html(data)
    HTML_OUT.write_text(html_str, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page()
        page.goto(HTML_OUT.as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(PDF_OUT),
            format="A4",
            print_background=True,
            display_header_footer=False,
            margin={"top": "16mm", "right": "14mm", "bottom": "16mm", "left": "14mm"},
        )
        browser.close()
    print(f"Generated PDF report: {PDF_OUT} ({PDF_OUT.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
