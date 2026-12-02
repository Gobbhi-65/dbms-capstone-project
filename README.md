# Online Food Ordering System — ADBMS Capstone Project

A complete hybrid-database **Online Food Ordering System** combining **MySQL 8.0** (3NF relational schema for ACID transactions & analytical reporting) with **MongoDB 9.0** (semi-structured menu details, nutrition, allergens, dietary tags, and customization add-ons), accompanied by a live Flask operations dashboard and a compiled PDF report.

## Project Structure

- `sql/`
  - `schema.sql` — 3NF relational schema (`food_ordering_db`) with 8 tables (`CUSTOMER`, `RESTAURANT`, `CATEGORY`, `FOOD_ITEM`, `ORDERS`, `ORDER_ITEM`, `PAYMENT`, `DELIVERY`), PKs, FKs, `UNIQUE`, and `CHECK` constraints.
  - `seed.sql` — Deterministic dataset (68,201 rows: 12 categories, 1,000 customers, 400 restaurants, 4,000 food items, 12,000 orders, 26,789 order items, 12,000 payments, 12,000 deliveries).
  - `queries.sql` — Multi-table `JOIN` order history, `v_restaurant_sales_summary` view, `RANK()` / `DENSE_RANK()` window functions, CTEs, monthly revenue breakdown, and delivery/payment analytics.
  - `indexes_benchmark.sql` — Before-vs-after `EXPLAIN ANALYZE` script creating composite B-Tree, `FULLTEXT`, and covering indexes.
- `mongodb/`
  - `menu_details.json` — 4,000 semi-structured dish documents linked to SQL `food_item_id` and `restaurant_id`.
  - `seed_menu_details.js` — `mongosh` script demonstrating batched `insertMany()` into `food_ordering_nosql.menu_details`.
  - `queries_aggregations.js` — Demonstrates `find()`, `updateOne()`, two `aggregate()` pipelines, and `COLLSCAN` vs. `IXSCAN` `explain("executionStats")` benchmarks.
- `app/`
  - `server.py` & `templates/dashboard.html` — Live Flask dashboard connected to MySQL 8.0 and MongoDB 9.0 (`http://127.0.0.1:5055`).
- `diagrams/`
  - `er_diagram.png` — Entity-Relationship diagram showing all 8 relational tables and the hybrid MongoDB link.
  - `index_benchmark_chart.png` — Before-vs-after median query latency comparison chart.
- `screenshots/` — High-resolution captures of live MySQL tables, ER diagram, SQL query outputs, MongoDB documents/aggregations, `EXPLAIN ANALYZE` benchmarks, and the live web dashboard.
- `report/`
  - `build_report.py` — Generates `Online_Food_Ordering_ADBMS_Report.pdf` directly from live MySQL + MongoDB metrics and frameless screenshots.
  - `Online_Food_Ordering_ADBMS_Report.pdf` — Final compiled 9-page capstone report.
- `scripts/`
  - `start_mysql.ps1` — Starts the project's isolated local MySQL 8.0 instance on `127.0.0.1:3307`.
  - `generate_seed_data.py`, `run_benchmarks.py`, `generate_charts_and_diagrams.py`, `capture_screenshots.py`.

## Quick Start

1. Start local MySQL 8.0 on port `3307` (if not already running):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\start_mysql.ps1
   ```
2. Run the live dashboard (`http://127.0.0.1:5055`):
   ```powershell
   python app\server.py
   ```
   *(Configure `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DB`, `MONGO_URI`, `MONGO_DB` via environment variables if pointing to a different database instance.)*
