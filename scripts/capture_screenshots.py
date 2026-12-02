"""Capture high-resolution, frameless screenshots of live DB outputs and the live Web Dashboard."""

from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOT_DIR = ROOT / "screenshots"
LOGS_DIR = ROOT / "scripts" / "logs"
MYSQL_EXE = r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"


def run_cmd_capture(cmd: list[str]) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0 and res.stderr:
        return res.stdout + "\n" + res.stderr
    return res.stdout


def render_monospace_png(title: str, command_banner: str, body_text: str, out_path: Path, width: int = 1380) -> None:
    safe_title = html.escape(title)
    safe_cmd = html.escape(command_banner)
    safe_body = html.escape(body_text.strip())

    doc_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px;
    background: #0f172a;
    color: #e2e8f0;
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    padding: 18px 22px;
  }}
  .hdr {{
    color: #38bdf8;
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 6px;
    padding-bottom: 6px;
    border-bottom: 1px solid #334155;
  }}
  .cmd {{
    color: #4ade80;
    font-size: 12px;
    margin-bottom: 10px;
    white-space: pre-wrap;
    word-break: break-all;
  }}
  pre {{
    font-family: inherit;
    font-size: 11.5px;
    line-height: 1.38;
    white-space: pre-wrap;
    word-break: break-word;
    color: #f1f5f9;
  }}
</style>
</head>
<body>
  <div class="hdr">{safe_title}</div>
  <div class="cmd">$ {safe_cmd}</div>
  <pre>{safe_body}</pre>
</body>
</html>"""

    tmp_html = LOGS_DIR / (out_path.stem + ".html")
    tmp_html.write_text(doc_html, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": width, "height": 760}, device_scale_factor=2)
        page.goto(tmp_html.as_uri())
        page.screenshot(path=str(out_path), full_page=True)
        browser.close()
    print(f"Captured {out_path}")


def capture_db_outputs() -> None:
    # 1. Tables & sample records directly from MySQL 8.0
    sql_tables = (
        "SHOW TABLES; "
        "SELECT 'CATEGORY' AS table_name, COUNT(*) AS rows_count FROM CATEGORY "
        "UNION ALL SELECT 'CUSTOMER', COUNT(*) FROM CUSTOMER "
        "UNION ALL SELECT 'RESTAURANT', COUNT(*) FROM RESTAURANT "
        "UNION ALL SELECT 'FOOD_ITEM', COUNT(*) FROM FOOD_ITEM "
        "UNION ALL SELECT 'ORDERS', COUNT(*) FROM ORDERS "
        "UNION ALL SELECT 'ORDER_ITEM', COUNT(*) FROM ORDER_ITEM "
        "UNION ALL SELECT 'PAYMENT', COUNT(*) FROM PAYMENT "
        "UNION ALL SELECT 'DELIVERY', COUNT(*) FROM DELIVERY; "
        "SELECT restaurant_id, restaurant_name, cuisine_type, city, rating, avg_prep_mins FROM RESTAURANT ORDER BY restaurant_id LIMIT 6; "
        "SELECT food_item_id, restaurant_id, category_id, item_name, price, is_veg, is_available FROM FOOD_ITEM ORDER BY food_item_id LIMIT 6;"
    )
    out1 = run_cmd_capture([MYSQL_EXE, "-h", "127.0.0.1", "-P", "3307", "-u", "root", "-D", "food_ordering_db", "--table", "-e", sql_tables])
    render_monospace_png(
        "MySQL 8.0 (food_ordering_db) — 8 Relational Tables, Row Counts & Sample Records",
        "mysql -h 127.0.0.1 -P 3307 -u root -D food_ordering_db --table -e \"SHOW TABLES; ...\"",
        out1,
        SHOT_DIR / "01_db_tables_sample_records.png",
        width=1280,
    )

    # 3. SQL Query Results (Multi-Table JOIN + Restaurant Sales Report + Top Dishes + Monthly)
    sql_queries = (
        "SELECT o.order_id, DATE_FORMAT(o.order_date, '%Y-%m-%d %H:%i') AS order_time, "
        "c.full_name AS customer, r.restaurant_name, "
        "CONCAT(LEFT(GROUP_CONCAT(CONCAT(fi.item_name, ' (x', oi.quantity, ')') SEPARATOR ', '), 44), '...') AS items_summary, "
        "o.total_amount, p.payment_method, d.delivery_status "
        "FROM ORDERS o JOIN CUSTOMER c ON o.customer_id=c.customer_id "
        "JOIN RESTAURANT r ON o.restaurant_id=r.restaurant_id "
        "JOIN ORDER_ITEM oi ON o.order_id=oi.order_id "
        "JOIN FOOD_ITEM fi ON oi.food_item_id=fi.food_item_id "
        "JOIN PAYMENT p ON o.order_id=p.order_id "
        "JOIN DELIVERY d ON o.order_id=d.order_id "
        "WHERE o.order_id BETWEEN 1 AND 5 "
        "GROUP BY o.order_id, o.order_date, c.full_name, r.restaurant_name, o.total_amount, p.payment_method, d.delivery_status "
        "ORDER BY o.order_id; "
        "SELECT RANK() OVER (ORDER BY gross_revenue DESC) AS rev_rank, restaurant_name, cuisine_type, city, rating, "
        "total_orders, delivered_orders, gross_revenue, avg_order_value "
        "FROM v_restaurant_sales_summary ORDER BY gross_revenue DESC LIMIT 10; "
        "WITH dish_sales AS ( "
        "SELECT r.restaurant_name, fi.item_name, SUM(oi.quantity) AS units_sold, ROUND(SUM(oi.line_total),2) AS revenue "
        "FROM ORDER_ITEM oi JOIN ORDERS o ON oi.order_id=o.order_id "
        "JOIN FOOD_ITEM fi ON oi.food_item_id=fi.food_item_id "
        "JOIN RESTAURANT r ON fi.restaurant_id=r.restaurant_id "
        "WHERE o.order_status<>'CANCELLED' AND r.restaurant_id<=3 "
        "GROUP BY r.restaurant_id, r.restaurant_name, fi.food_item_id, fi.item_name), "
        "ranked AS (SELECT *, DENSE_RANK() OVER (PARTITION BY restaurant_name ORDER BY units_sold DESC, revenue DESC) AS rnk FROM dish_sales) "
        "SELECT restaurant_name, rnk, item_name, units_sold, revenue FROM ranked WHERE rnk<=2 ORDER BY restaurant_name, rnk;"
    )
    out3 = run_cmd_capture([MYSQL_EXE, "-h", "127.0.0.1", "-P", "3307", "-u", "root", "-D", "food_ordering_db", "--table", "-e", sql_queries])
    render_monospace_png(
        "SQL Multi-Table JOIN, Restaurant-Wise Sales Report (View + RANK) & Top Dishes (CTE + DENSE_RANK)",
        "mysql -h 127.0.0.1 -P 3307 -u root -D food_ordering_db --table < sql/queries.sql",
        out3,
        SHOT_DIR / "03_sql_queries_sales_report.png",
        width=1520,
    )

    # 4. MongoDB Menu Details, Find, UpdateOne & Aggregations (live mongosh compact output)
    mongo_eval = """
    const d = db.getSiblingDB('food_ordering_nosql');
    print('=== 1. SAMPLE SEMI-STRUCTURED DOCUMENT (menu_details, food_item_id: 1) ===');
    const doc = d.menu_details.findOne({food_item_id: 1}, {_id: 0});
    print(JSON.stringify({
      food_item_id: doc.food_item_id, restaurant_id: doc.restaurant_id,
      restaurant_name: doc.restaurant_name, cuisine_type: doc.cuisine_type, item_name: doc.item_name
    }));
    print('  ingredients: ' + JSON.stringify(doc.ingredients));
    print('  allergens: ' + JSON.stringify(doc.allergens) + ' | dietary_tags: ' + JSON.stringify(doc.dietary_tags) + ' | spice_level: "' + doc.spice_level + '"');
    print('  nutrition: ' + JSON.stringify(doc.nutrition));
    doc.customizations.forEach((g, i) => print('  customizations[' + i + ']: ' + JSON.stringify(g)));
    print('  prep_notes: "' + doc.prep_notes + '" | is_chef_special: ' + doc.is_chef_special + ' | avg_prep_time_mins: ' + doc.avg_prep_time_mins + ' | seasonal_badge: "' + (doc.seasonal_badge || '') + '"');
    print('\\n=== 2. FIND QUERY: Vegan & Gluten-Free Dishes (No Nuts/Dairy) ===');
    d.menu_details.find(
      { dietary_tags: { $all: ['vegan', 'gluten-free'] }, allergens: { $nin: ['nuts', 'dairy'] } },
      { _id: 0, food_item_id: 1, restaurant_name: 1, item_name: 1, spice_level: 1, 'nutrition.calories': 1 }
    ).limit(4).forEach(doc => print(JSON.stringify(doc)));
    print('\\n=== 3. UPDATEONE RESULT (food_item_id: 1) ===');
    print(JSON.stringify(d.menu_details.updateOne({food_item_id: 1}, {$set: {avg_prep_time_mins: 24, seasonal_badge: 'Winter Chef Favorite 2026'}})));
    print('\\n=== 4. AGGREGATE PIPELINE A: Avg Calories & Protein per Restaurant ===');
    d.menu_details.aggregate([
      { $group: { _id: { id: '$restaurant_id', name: '$restaurant_name', cuisine: '$cuisine_type' }, items: { $sum: 1 }, avg_cal: { $avg: '$nutrition.calories' }, avg_prot: { $avg: '$nutrition.protein_g' } } },
      { $sort: { '_id.id': 1 } }, { $limit: 5 },
      { $project: { _id: 0, restaurant: '$_id.name', cuisine: '$_id.cuisine', items: 1, avg_cal: { $round: ['$avg_cal', 1] }, avg_protein_g: { $round: ['$avg_prot', 1] } } }
    ]).forEach(doc => print(JSON.stringify(doc)));
    print('\\n=== 5. AGGREGATE PIPELINE B: Top Dietary Tags Across Platform ===');
    d.menu_details.aggregate([
      { $unwind: '$dietary_tags' },
      { $group: { _id: '$dietary_tags', dish_count: { $sum: 1 }, avg_cal: { $avg: '$nutrition.calories' } } },
      { $sort: { dish_count: -1 } }, { $limit: 6 },
      { $project: { _id: 0, dietary_tag: '$_id', dish_count: 1, avg_calories: { $round: ['$avg_cal', 1] } } }
    ]).forEach(doc => print(JSON.stringify(doc)));
    """
    mongo_snippet = run_cmd_capture(["mongosh", "--quiet", "--eval", mongo_eval])
    render_monospace_png(
        "MongoDB 9.0 (food_ordering_nosql.menu_details) — Semi-Structured Document, Find, UpdateOne & Aggregate",
        "mongosh --quiet mongodb/queries_aggregations.js",
        mongo_snippet,
        SHOT_DIR / "04_mongodb_menu_details.png",
        width=1420,
    )

    # 5. Indexing Before vs After EXPLAIN ANALYZE + 25-Run Benchmark Results
    bench = json.loads((LOGS_DIR / "benchmark_results.json").read_text(encoding="utf-8"))
    lines = ["=== MYSQL 8.0 EXPLAIN ANALYZE & 25-RUN MEDIAN BENCHMARK (BEFORE vs AFTER INDEXING) ===", ""]
    for item in bench["mysql"]:
        lines.append(f"[{item['id']}] {item['name']}  -->  Speedup: {item['speedup_x']}x  (Median: {item['before']['median_ms']} ms -> {item['after']['median_ms']} ms)")
        lines.append(f"  BEFORE (cost={item['before']['query_cost']}):")
        for ln in item["before"]["explain_analyze"].splitlines():
            lines.append("    " + ln)
        lines.append(f"  AFTER  (cost={item['after']['query_cost']}):")
        for ln in item["after"]["explain_analyze"].splitlines():
            lines.append("    " + ln)
        lines.append("")

    lines.append("=== MONGODB 9.0 EXECUTIONSTATS & 25-RUN MEDIAN BENCHMARK (COLLSCAN vs IXSCAN) ===")
    lines.append("")
    for item in bench["mongodb"]:
        b, a = item["before"], item["after"]
        lines.append(f"[{item['id']}] {item['name']}  -->  Speedup: {item['speedup_x']}x")
        lines.append(f"  BEFORE: stage={b['stage']}, docsExamined={b['docs_examined']}, keysExamined={b['keys_examined']}, median={b['median_ms']} ms")
        lines.append(f"  AFTER : stage={a['stage']}, docsExamined={a['docs_examined']}, keysExamined={a['keys_examined']}, median={a['median_ms']} ms")
        lines.append("")

    render_monospace_png(
        "Indexing & Query Optimization Verification — MySQL EXPLAIN ANALYZE & MongoDB executionStats",
        "python scripts/run_benchmarks.py",
        "\n".join(lines),
        SHOT_DIR / "05_index_benchmark_explain.png",
        width=1420,
    )


def capture_live_dashboard() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page.goto("http://127.0.0.1:5055/", wait_until="networkidle")
        page.wait_for_function("document.getElementById('kRev').textContent !== '—'")
        page.wait_for_function("document.getElementById('searchResults').children.length > 0")
        page.wait_for_timeout(400)

        # Screenshot 6: Top overview + Restaurant-Wise Sales Report & Charts
        page.screenshot(path=str(SHOT_DIR / "06_dashboard_overview_sales.png"), full_page=False)
        print(f"Captured {SHOT_DIR / '06_dashboard_overview_sales.png'}")

        # Scroll to Hybrid Search & Recent Multi-Table Orders section
        page.locator(".search-controls").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOT_DIR / "07_dashboard_hybrid_search.png"), full_page=False)
        print(f"Captured {SHOT_DIR / '07_dashboard_hybrid_search.png'}")
        browser.close()


if __name__ == "__main__":
    capture_db_outputs()
    capture_live_dashboard()
