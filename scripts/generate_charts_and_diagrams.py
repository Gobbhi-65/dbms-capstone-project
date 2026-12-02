"""Generate ER Diagram (PNG) and Indexing Performance Comparison Chart (PNG)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DIAG_DIR = ROOT / "diagrams"
SHOT_DIR = ROOT / "screenshots"
BENCH_JSON = ROOT / "scripts" / "logs" / "benchmark_results.json"


def build_benchmark_chart() -> None:
    data = json.loads(BENCH_JSON.read_text(encoding="utf-8"))
    mysql = data["mysql"]
    mongo = data["mongodb"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=240)
    fig.patch.set_facecolor("#ffffff")

    # Left panel: MySQL 8.0
    short_m = {
        "B1": "B1: Restaurant\nCity+Cuisine+Rating",
        "B2": "B2: Veg Food\nPrice Range (Top 25)",
        "B3": "B3: Food Keyword\nSearch ('Truffle')",
        "B4": "B4: Q4 Delivered\nRevenue Aggregation",
    }
    labels_m = [short_m.get(r["id"], r["id"]) for r in mysql]
    bef_m = [r["before"]["median_ms"] for r in mysql]
    aft_m = [r["after"]["median_ms"] for r in mysql]
    spd_m = [r["speedup_x"] for r in mysql]

    x1 = np.arange(len(mysql))
    w = 0.35
    b1 = ax1.bar(x1 - w / 2, bef_m, w, label="Before Indexing (Table/Full Scan)", color="#ef4444", alpha=0.88)
    b2 = ax1.bar(x1 + w / 2, aft_m, w, label="After Indexing (B-Tree / FULLTEXT / Covering)", color="#2563eb", alpha=0.92)

    ax1.set_title("MySQL 8.0 Query Latency (25-Run Median, ms)", fontsize=11.5, fontweight="bold", pad=12, color="#0f172a")
    ax1.set_ylabel("Execution Time (ms) — Lower is Better", fontsize=9.5, color="#334155")
    ax1.set_xticks(x1)
    ax1.set_xticklabels(labels_m, fontsize=8.3, color="#1e293b")
    ax1.grid(axis="y", linestyle="--", alpha=0.45, color="#cbd5e1")
    ax1.set_axisbelow(True)
    ax1.set_ylim(0, max(bef_m) * 1.24)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")

    for rect, val in zip(b1, bef_m):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 0.25, f"{val:.2f}", ha="center", va="bottom", fontsize=8, color="#991b1b", fontweight="bold")
    for rect, val, sp in zip(b2, aft_m, spd_m):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 0.25, f"{val:.2f}\n({sp}x)", ha="center", va="bottom", fontsize=8, color="#1d4ed8", fontweight="bold")

    # Right panel: MongoDB 9.0
    short_no = {
        "M1": "M1: Lookup by\nfood_item_id",
        "M2": "M2: Restaurant +\nCalories <= 550",
        "M3": "M3: Dietary (keto)\n+ Spice (hot)",
    }
    labels_no = [short_no.get(r["id"], r["id"]) for r in mongo]
    bef_no = [r["before"]["median_ms"] for r in mongo]
    aft_no = [r["after"]["median_ms"] for r in mongo]
    spd_no = [r["speedup_x"] for r in mongo]

    x2 = np.arange(len(mongo))
    c1 = ax2.bar(x2 - w / 2, bef_no, w, label="Before Indexing (COLLSCAN: 4,000 docs)", color="#f97316", alpha=0.88)
    c2 = ax2.bar(x2 + w / 2, aft_no, w, label="After Indexing (IXSCAN / EXPRESS_IXSCAN)", color="#059669", alpha=0.92)

    ax2.set_title("MongoDB 9.0 Query Latency (25-Run Median, ms)", fontsize=11.5, fontweight="bold", pad=12, color="#0f172a")
    ax2.set_ylabel("Execution Time (ms) — Lower is Better", fontsize=9.5, color="#334155")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels_no, fontsize=8.3, color="#1e293b")
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color="#cbd5e1")
    ax2.set_axisbelow(True)
    ax2.set_ylim(0, max(bef_no) * 1.26)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, fontsize=8.5, loc="upper left")

    for rect, val in zip(c1, bef_no):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.06, f"{val:.2f}", ha="center", va="bottom", fontsize=8, color="#9a3412", fontweight="bold")
    for rect, val, sp in zip(c2, aft_no, spd_no):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.06, f"{val:.2f}\n({sp}x)", ha="center", va="bottom", fontsize=8, color="#047857", fontweight="bold")

    plt.tight_layout(pad=2.0)
    out_path = DIAG_DIR / "index_benchmark_chart.png"
    plt.savefig(out_path, dpi=240, facecolor="#ffffff")
    plt.close(fig)
    print(f"Saved {out_path}")


ER_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1520px;
    height: 980px;
    background: #ffffff;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    padding: 24px 28px;
    color: #0f172a;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 2px solid #e2e8f0;
  }
  .header h1 { font-size: 20px; font-weight: 700; color: #0f172a; }
  .header span { font-size: 12.5px; color: #475569; font-weight: 600; }
  .canvas {
    position: relative;
    width: 1464px;
    height: 878px;
    background: #fcfdff;
    border: 1px solid #e2e8f0;
  }
  svg.links {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }
  .entity {
    position: absolute;
    background: #ffffff;
    border: 1.8px solid #1e3a8a;
    border-radius: 6px;
    width: 270px;
    overflow: hidden;
  }
  .entity.nosql {
    border-color: #065f46;
    border-style: dashed;
    width: 315px;
  }
  .ent-head {
    background: #1e3a8a;
    color: #ffffff;
    padding: 6px 10px;
    font-size: 12.5px;
    font-weight: 700;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .entity.nosql .ent-head {
    background: #047857;
  }
  .ent-head .sub { font-size: 10px; opacity: 0.85; font-weight: 500; }
  .ent-body { padding: 5px 0; font-size: 11px; }
  .attr {
    display: flex;
    justify-content: space-between;
    padding: 2.5px 10px;
    border-bottom: 1px solid #f1f5f9;
  }
  .attr:last-child { border-bottom: none; }
  .attr .left { display: flex; align-items: center; gap: 5px; font-weight: 500; }
  .attr .type { color: #64748b; font-size: 10px; font-family: Consolas, monospace; }
  .kbadge {
    font-size: 9px;
    font-weight: 700;
    padding: 1px 4px;
    border-radius: 3px;
    color: #fff;
  }
  .pk { background: #d97706; }
  .fk { background: #2563eb; }
  .uk { background: #7c3aed; }
  .doc { background: #059669; }
  .legend {
    position: absolute;
    bottom: 14px;
    left: 20px;
    display: flex;
    gap: 18px;
    font-size: 11.5px;
    color: #334155;
    background: #f8fafc;
    padding: 7px 14px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
  }
</style>
</head>
<body>
  <div class="header">
    <h1>Entity-Relationship (ER) Diagram — Online Food Ordering System (Hybrid 3NF SQL + MongoDB)</h1>
    <span>MySQL 8.0 (food_ordering_db: 8 Relational Tables) &harr; MongoDB 9.0 (food_ordering_nosql.menu_details)</span>
  </div>
  <div class="canvas">
    <svg class="links" viewBox="0 0 1464 878">
      <defs>
        <marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="#334155" />
        </marker>
        <marker id="arrow-green" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 Z" fill="#047857" />
        </marker>
      </defs>

      <!-- CUSTOMER (x=28..298, y=24..284) to ORDERS (x=405..675, y=24..314) : 1:N -->
      <path d="M 298 130 L 405 130" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="312" y="122" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="380" y="122" font-size="11" font-weight="700" fill="#1e293b">N</text>
      <text x="328" y="146" font-size="10.5" fill="#475569">places</text>

      <!-- RESTAURANT (x=28..298, y=350..625) to ORDERS (x=405..675, y=24..314) : 1:N -->
      <path d="M 298 415 L 355 415 L 355 235 L 405 235" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="308" y="407" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="384" y="227" font-size="11" font-weight="700" fill="#1e293b">N</text>
      <text x="310" y="325" font-size="10.5" fill="#475569">receives</text>

      <!-- RESTAURANT (x=28..298, y=350..625) to FOOD_ITEM (x=405..675, y=545..805) : 1:N -->
      <path d="M 298 565 L 405 565" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="308" y="557" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="384" y="557" font-size="11" font-weight="700" fill="#1e293b">N</text>
      <text x="326" y="582" font-size="10.5" fill="#475569">offers</text>

      <!-- CATEGORY (x=28..298, y=685..805) to FOOD_ITEM (x=405..675, y=545..805) : 1:N -->
      <path d="M 298 745 L 405 745" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="308" y="737" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="384" y="737" font-size="11" font-weight="700" fill="#1e293b">N</text>
      <text x="315" y="762" font-size="10.5" fill="#475569">classifies</text>

      <!-- ORDERS (x=405..675, y=24..314) to ORDER_ITEM (x=405..675, y=355..510) : 1:N -->
      <path d="M 540 314 L 540 355" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="548" y="330" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="548" y="350" font-size="11" font-weight="700" fill="#1e293b">N</text>
      <text x="556" y="340" font-size="10.5" fill="#475569">contains</text>

      <!-- FOOD_ITEM (x=405..675, y=545..805) to ORDER_ITEM (x=405..675, y=355..510) : 1:N -->
      <path d="M 540 545 L 540 510" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="548" y="538" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="548" y="521" font-size="11" font-weight="700" fill="#1e293b">N</text>
      <text x="556" y="531" font-size="10.5" fill="#475569">included in</text>

      <!-- ORDERS (x=405..675, y=24..314) to PAYMENT (x=780..1050, y=24..240) : 1:1 -->
      <path d="M 675 110 L 780 110" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="688" y="102" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="760" y="102" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="705" y="126" font-size="10.5" fill="#475569">settled by</text>

      <!-- ORDERS (x=405..675, y=24..314) to DELIVERY (x=780..1050, y=275..520) : 1:1 -->
      <path d="M 675 240 L 725 240 L 725 360 L 780 360" stroke="#334155" stroke-width="2" fill="none" marker-end="url(#arrow)" />
      <text x="688" y="232" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="760" y="352" font-size="11" font-weight="700" fill="#1e293b">1</text>
      <text x="682" y="315" font-size="10.5" fill="#475569">fulfilled by</text>

      <!-- Hybrid link: FOOD_ITEM to MongoDB menu_details (x=1120..1435, y=420..815) : 1:1 Doc Link -->
      <path d="M 675 645 L 1120 645" stroke="#047857" stroke-width="2.4" stroke-dasharray="7,5" fill="none" marker-end="url(#arrow-green)" />
      <text x="690" y="636" font-size="11" font-weight="700" fill="#047857">1</text>
      <text x="1062" y="636" font-size="11" font-weight="700" fill="#047857">1 (Doc)</text>
      <text x="795" y="636" font-size="11" font-weight="600" fill="#047857">Hybrid Link via food_item_id &amp; restaurant_id</text>
    </svg>

    <!-- 1. CUSTOMER -->
    <div class="entity" style="left: 28px; top: 24px;">
      <div class="ent-head"><span>CUSTOMER</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> customer_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">full_name</span><span class="type">VARCHAR(100)</span></div>
        <div class="attr"><span class="left"><span class="kbadge uk">UK</span> email</span><span class="type">VARCHAR(120)</span></div>
        <div class="attr"><span class="left"><span class="kbadge uk">UK</span> phone</span><span class="type">VARCHAR(20)</span></div>
        <div class="attr"><span class="left">street_address</span><span class="type">VARCHAR(200)</span></div>
        <div class="attr"><span class="left">city</span><span class="type">VARCHAR(60)</span></div>
        <div class="attr"><span class="left">postal_code</span><span class="type">VARCHAR(12)</span></div>
        <div class="attr"><span class="left">registered_at</span><span class="type">DATETIME</span></div>
        <div class="attr"><span class="left">is_active</span><span class="type">TINYINT(1)</span></div>
      </div>
    </div>

    <!-- 2. RESTAURANT -->
    <div class="entity" style="left: 28px; top: 350px;">
      <div class="ent-head"><span>RESTAURANT</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> restaurant_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">restaurant_name</span><span class="type">VARCHAR(120)</span></div>
        <div class="attr"><span class="left">cuisine_type</span><span class="type">VARCHAR(60)</span></div>
        <div class="attr"><span class="left">city</span><span class="type">VARCHAR(60)</span></div>
        <div class="attr"><span class="left">address</span><span class="type">VARCHAR(200)</span></div>
        <div class="attr"><span class="left">phone</span><span class="type">VARCHAR(20)</span></div>
        <div class="attr"><span class="left">rating</span><span class="type">DECIMAL(3,2)</span></div>
        <div class="attr"><span class="left">avg_prep_mins</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">is_active</span><span class="type">TINYINT(1)</span></div>
        <div class="attr"><span class="left">onboarded_at</span><span class="type">DATE</span></div>
      </div>
    </div>

    <!-- 3. CATEGORY -->
    <div class="entity" style="left: 28px; top: 685px;">
      <div class="ent-head"><span>CATEGORY</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> category_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge uk">UK</span> category_name</span><span class="type">VARCHAR(60)</span></div>
        <div class="attr"><span class="left">description</span><span class="type">VARCHAR(255)</span></div>
      </div>
    </div>

    <!-- 5. ORDERS -->
    <div class="entity" style="left: 405px; top: 24px;">
      <div class="ent-head"><span>ORDERS</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> order_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span> customer_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span> restaurant_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">order_date</span><span class="type">DATETIME</span></div>
        <div class="attr"><span class="left">order_status</span><span class="type">ENUM(...)</span></div>
        <div class="attr"><span class="left">delivery_address</span><span class="type">VARCHAR(255)</span></div>
        <div class="attr"><span class="left">subtotal_amount</span><span class="type">DECIMAL(10,2)</span></div>
        <div class="attr"><span class="left">tax_amount</span><span class="type">DECIMAL(10,2)</span></div>
        <div class="attr"><span class="left">delivery_fee</span><span class="type">DECIMAL(10,2)</span></div>
        <div class="attr"><span class="left">total_amount</span><span class="type">DECIMAL(10,2)</span></div>
      </div>
    </div>

    <!-- 6. ORDER_ITEM -->
    <div class="entity" style="left: 405px; top: 355px;">
      <div class="ent-head"><span>ORDER_ITEM</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> order_item_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span> order_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span> food_item_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">quantity</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">unit_price</span><span class="type">DECIMAL(10,2)</span></div>
        <div class="attr"><span class="left">line_total</span><span class="type">DECIMAL(10,2)</span></div>
      </div>
    </div>

    <!-- 4. FOOD_ITEM -->
    <div class="entity" style="left: 405px; top: 545px;">
      <div class="ent-head"><span>FOOD_ITEM</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> food_item_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span> restaurant_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span> category_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">item_name</span><span class="type">VARCHAR(120)</span></div>
        <div class="attr"><span class="left">description</span><span class="type">VARCHAR(300)</span></div>
        <div class="attr"><span class="left">price</span><span class="type">DECIMAL(10,2)</span></div>
        <div class="attr"><span class="left">is_veg</span><span class="type">TINYINT(1)</span></div>
        <div class="attr"><span class="left">is_available</span><span class="type">TINYINT(1)</span></div>
        <div class="attr"><span class="left">created_at</span><span class="type">DATETIME</span></div>
      </div>
    </div>

    <!-- 7. PAYMENT -->
    <div class="entity" style="left: 780px; top: 24px;">
      <div class="ent-head"><span>PAYMENT</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> payment_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span><span class="kbadge uk">UK</span> order_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">payment_method</span><span class="type">ENUM(...)</span></div>
        <div class="attr"><span class="left">payment_status</span><span class="type">ENUM(...)</span></div>
        <div class="attr"><span class="left">amount_paid</span><span class="type">DECIMAL(10,2)</span></div>
        <div class="attr"><span class="left"><span class="kbadge uk">UK</span> transaction_ref</span><span class="type">VARCHAR(64)</span></div>
        <div class="attr"><span class="left">paid_at</span><span class="type">DATETIME</span></div>
      </div>
    </div>

    <!-- 8. DELIVERY -->
    <div class="entity" style="left: 780px; top: 275px;">
      <div class="ent-head"><span>DELIVERY</span><span class="sub">MySQL</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">PK</span> delivery_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left"><span class="kbadge fk">FK</span><span class="kbadge uk">UK</span> order_id</span><span class="type">INT</span></div>
        <div class="attr"><span class="left">partner_name</span><span class="type">VARCHAR(80)</span></div>
        <div class="attr"><span class="left">partner_phone</span><span class="type">VARCHAR(20)</span></div>
        <div class="attr"><span class="left">delivery_status</span><span class="type">ENUM(...)</span></div>
        <div class="attr"><span class="left">assigned_at</span><span class="type">DATETIME</span></div>
        <div class="attr"><span class="left">picked_up_at</span><span class="type">DATETIME</span></div>
        <div class="attr"><span class="left">delivered_at</span><span class="type">DATETIME</span></div>
        <div class="attr"><span class="left">distance_km</span><span class="type">DECIMAL(5,2)</span></div>
      </div>
    </div>

    <!-- MongoDB Document Collection -->
    <div class="entity nosql" style="left: 1120px; top: 410px;">
      <div class="ent-head"><span>menu_details</span><span class="sub">MongoDB Collection</span></div>
      <div class="ent-body">
        <div class="attr"><span class="left"><span class="kbadge pk">_id</span> ObjectId</span><span class="type">BSON</span></div>
        <div class="attr"><span class="left"><span class="kbadge doc">REF</span> food_item_id (Unique Idx)</span><span class="type">Int32</span></div>
        <div class="attr"><span class="left"><span class="kbadge doc">REF</span> restaurant_id</span><span class="type">Int32</span></div>
        <div class="attr"><span class="left">ingredients[]</span><span class="type">Array&lt;String&gt;</span></div>
        <div class="attr"><span class="left">allergens[]</span><span class="type">Array&lt;String&gt;</span></div>
        <div class="attr"><span class="left">dietary_tags[]</span><span class="type">Array&lt;String&gt;</span></div>
        <div class="attr"><span class="left">spice_level</span><span class="type">String</span></div>
        <div class="attr"><span class="left">nutrition { cal, protein, carbs, fat }</span><span class="type">SubDoc</span></div>
        <div class="attr"><span class="left">customizations[] { group, options[] }</span><span class="type">NestedArr</span></div>
        <div class="attr"><span class="left">prep_notes / is_chef_special</span><span class="type">Mixed</span></div>
        <div class="attr"><span class="left">baking_method / grill_style (opt)</span><span class="type">Semi-Struct</span></div>
      </div>
    </div>

    <div class="legend">
      <span><span class="kbadge pk">PK</span> Primary Key</span>
      <span><span class="kbadge fk">FK</span> Foreign Key</span>
      <span><span class="kbadge uk">UK</span> Unique Key</span>
      <span><span class="kbadge doc">REF</span> Cross-DB Reference</span>
      <span><strong>Solid Arrow</strong>: 3NF Relational Foreign Key (1:N / 1:1)</span>
      <span><strong style="color:#047857;">Dashed Green Arrow</strong>: Hybrid SQL &harr; MongoDB Link</span>
    </div>
  </div>
</body>
</html>
"""


def build_er_diagram() -> None:
    html_path = DIAG_DIR / "er_diagram.html"
    png_path = DIAG_DIR / "er_diagram.png"
    html_path.write_text(ER_HTML, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1520, "height": 980}, device_scale_factor=2)
        page.goto(html_path.as_uri())
        page.screenshot(path=str(png_path), full_page=True)
        browser.close()

    shutil.copyfile(png_path, SHOT_DIR / "02_er_diagram.png")
    print(f"Saved {png_path} and copied to {SHOT_DIR / '02_er_diagram.png'}")


if __name__ == "__main__":
    build_benchmark_chart()
    build_er_diagram()
