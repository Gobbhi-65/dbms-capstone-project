-- ============================================================================
-- Online Food Ordering System - Core ADBMS SQL Queries & Analytics
-- ============================================================================
USE food_ordering_db;

-- ----------------------------------------------------------------------------
-- Q1. Sample Records Check Across Core Tables
-- ----------------------------------------------------------------------------
SELECT restaurant_id, restaurant_name, cuisine_type, city, rating, avg_prep_mins
FROM RESTAURANT
ORDER BY restaurant_id
LIMIT 8;

SELECT food_item_id, restaurant_id, category_id, item_name, price, is_veg, is_available
FROM FOOD_ITEM
ORDER BY food_item_id
LIMIT 8;

-- ----------------------------------------------------------------------------
-- Q2. Multi-Table JOIN: Customer Order History with Items, Payment & Delivery
-- ----------------------------------------------------------------------------
SELECT
    o.order_id,
    DATE_FORMAT(o.order_date, '%Y-%m-%d %H:%i') AS order_time,
    c.full_name AS customer_name,
    c.city AS customer_city,
    r.restaurant_name,
    GROUP_CONCAT(CONCAT(fi.item_name, ' (x', oi.quantity, ')') ORDER BY fi.item_name SEPARATOR ', ') AS ordered_items,
    o.total_amount,
    p.payment_method,
    p.payment_status,
    d.partner_name,
    d.delivery_status,
    d.distance_km
FROM ORDERS o
JOIN CUSTOMER c     ON o.customer_id = c.customer_id
JOIN RESTAURANT r   ON o.restaurant_id = r.restaurant_id
JOIN ORDER_ITEM oi  ON o.order_id = oi.order_id
JOIN FOOD_ITEM fi   ON oi.food_item_id = fi.food_item_id
JOIN PAYMENT p      ON o.order_id = p.order_id
JOIN DELIVERY d     ON o.order_id = d.order_id
WHERE o.order_id BETWEEN 1 AND 12
GROUP BY
    o.order_id, o.order_date, c.full_name, c.city, r.restaurant_name,
    o.total_amount, p.payment_method, p.payment_status,
    d.partner_name, d.delivery_status, d.distance_km
ORDER BY o.order_id;

-- ----------------------------------------------------------------------------
-- Q3. View + Window Function: Restaurant-Wise Sales Summary & Revenue Ranking
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_restaurant_sales_summary AS
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.cuisine_type,
    r.city,
    r.rating,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(CASE WHEN o.order_status = 'DELIVERED' THEN 1 ELSE 0 END) AS delivered_orders,
    SUM(CASE WHEN o.order_status = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_orders,
    COALESCE(ROUND(SUM(CASE WHEN o.order_status <> 'CANCELLED' THEN o.total_amount ELSE 0 END), 2), 0.00) AS gross_revenue,
    COALESCE(ROUND(AVG(CASE WHEN o.order_status <> 'CANCELLED' THEN o.total_amount END), 2), 0.00) AS avg_order_value
FROM RESTAURANT r
LEFT JOIN ORDERS o ON r.restaurant_id = o.restaurant_id
GROUP BY r.restaurant_id, r.restaurant_name, r.cuisine_type, r.city, r.rating;

SELECT
    RANK() OVER (ORDER BY gross_revenue DESC) AS revenue_rank,
    restaurant_id,
    restaurant_name,
    cuisine_type,
    city,
    rating,
    total_orders,
    delivered_orders,
    cancelled_orders,
    gross_revenue,
    avg_order_value
FROM v_restaurant_sales_summary
ORDER BY gross_revenue DESC
LIMIT 15;

-- ----------------------------------------------------------------------------
-- Q4. CTE + DENSE_RANK(): Top-Selling Food Items per Flagship Restaurant
-- ----------------------------------------------------------------------------
WITH dish_sales AS (
    SELECT
        r.restaurant_id,
        r.restaurant_name,
        fi.item_name,
        c.category_name,
        SUM(oi.quantity) AS units_sold,
        ROUND(SUM(oi.line_total), 2) AS item_revenue
    FROM ORDER_ITEM oi
    JOIN ORDERS o      ON oi.order_id = o.order_id
    JOIN FOOD_ITEM fi  ON oi.food_item_id = fi.food_item_id
    JOIN RESTAURANT r  ON fi.restaurant_id = r.restaurant_id
    JOIN CATEGORY c    ON fi.category_id = c.category_id
    WHERE o.order_status <> 'CANCELLED'
      AND r.restaurant_id <= 5
    GROUP BY r.restaurant_id, r.restaurant_name, fi.food_item_id, fi.item_name, c.category_name
),
ranked_dishes AS (
    SELECT
        *,
        DENSE_RANK() OVER (PARTITION BY restaurant_id ORDER BY units_sold DESC, item_revenue DESC) AS dish_rank
    FROM dish_sales
)
SELECT
    restaurant_name,
    dish_rank,
    item_name,
    category_name,
    units_sold,
    item_revenue
FROM ranked_dishes
WHERE dish_rank <= 3
ORDER BY restaurant_id, dish_rank;

-- ----------------------------------------------------------------------------
-- Q5. Monthly Revenue Breakdown & Cumulative Running Total (Window Function)
-- ----------------------------------------------------------------------------
WITH monthly_rev AS (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS order_month,
        COUNT(*) AS orders_count,
        ROUND(SUM(total_amount), 2) AS monthly_revenue,
        ROUND(AVG(total_amount), 2) AS avg_ticket
    FROM ORDERS
    WHERE order_status <> 'CANCELLED'
    GROUP BY DATE_FORMAT(order_date, '%Y-%m')
)
SELECT
    order_month,
    orders_count,
    monthly_revenue,
    avg_ticket,
    ROUND(SUM(monthly_revenue) OVER (ORDER BY order_month), 2) AS cumulative_revenue
FROM monthly_rev
ORDER BY order_month;

-- ----------------------------------------------------------------------------
-- Q6. Payment Method Breakdown & City Delivery SLA Performance
-- ----------------------------------------------------------------------------
SELECT
    p.payment_method,
    COUNT(*) AS tx_count,
    SUM(CASE WHEN p.payment_status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed_cnt,
    SUM(CASE WHEN p.payment_status = 'REFUNDED' THEN 1 ELSE 0 END) AS refunded_cnt,
    ROUND(SUM(CASE WHEN p.payment_status = 'COMPLETED' THEN p.amount_paid ELSE 0 END), 2) AS settled_volume
FROM PAYMENT p
GROUP BY p.payment_method
ORDER BY settled_volume DESC;

SELECT
    r.city,
    COUNT(d.delivery_id) AS completed_deliveries,
    ROUND(AVG(d.distance_km), 2) AS avg_distance_km,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, d.assigned_at, d.delivered_at)), 1) AS avg_delivery_mins
FROM DELIVERY d
JOIN ORDERS o     ON d.order_id = o.order_id
JOIN RESTAURANT r ON o.restaurant_id = r.restaurant_id
WHERE d.delivery_status = 'DELIVERED'
GROUP BY r.city
ORDER BY avg_delivery_mins ASC;
