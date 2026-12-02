-- ============================================================================
-- Online Food Ordering System - Indexing & Query Performance Benchmark
-- Run BEFORE creating secondary indexes, then create indexes, then run AFTER.
-- ============================================================================
USE food_ordering_db;

-- ============================================================================
-- PHASE 1: BEFORE INDEXING (Baseline Execution Plans)
-- ============================================================================
SELECT '=== PHASE 1: BEFORE SECONDARY INDEXES ===' AS benchmark_stage;

-- Query B1: Restaurant multi-attribute search (city + cuisine_type + rating)
EXPLAIN ANALYZE
SELECT restaurant_id, restaurant_name, cuisine_type, city, rating, avg_prep_mins
FROM RESTAURANT
WHERE city = 'New York'
  AND cuisine_type = 'Italian'
  AND is_active = 1
  AND rating >= 4.50
ORDER BY rating DESC;

-- Query B2: Food Item filtered search (availability + veg + price range)
EXPLAIN ANALYZE
SELECT food_item_id, restaurant_id, item_name, price, is_veg
FROM FOOD_ITEM
WHERE is_available = 1
  AND is_veg = 1
  AND price BETWEEN 12.00 AND 13.50
ORDER BY price ASC
LIMIT 25;

-- Query B3: Food Item keyword search (LIKE wildcard scan before FULLTEXT)
EXPLAIN ANALYZE
SELECT food_item_id, restaurant_id, item_name, price
FROM FOOD_ITEM
WHERE is_available = 1
  AND (item_name LIKE '%Truffle%' OR description LIKE '%Truffle%')
ORDER BY price ASC;

-- Query B4: Order Status + Date Range Aggregation
EXPLAIN ANALYZE
SELECT restaurant_id, COUNT(*) AS order_cnt, ROUND(SUM(total_amount), 2) AS revenue
FROM ORDERS
WHERE order_status = 'DELIVERED'
  AND order_date BETWEEN '2026-09-01 00:00:00' AND '2026-11-30 23:59:59'
GROUP BY restaurant_id
ORDER BY revenue DESC
LIMIT 10;

-- ============================================================================
-- PHASE 2: CREATE SECONDARY & FULLTEXT INDEXES
-- ============================================================================
SELECT '=== PHASE 2: CREATING OPTIMIZED INDEXES ===' AS benchmark_stage;

CREATE INDEX idx_rest_city_cuisine_active_rating
    ON RESTAURANT (city, cuisine_type, is_active, rating);

CREATE INDEX idx_food_avail_veg_price
    ON FOOD_ITEM (is_available, is_veg, price);

CREATE FULLTEXT INDEX ft_food_name_desc
    ON FOOD_ITEM (item_name, description);

CREATE INDEX idx_orders_status_date_rest_amt
    ON ORDERS (order_status, order_date, restaurant_id, total_amount);

ANALYZE TABLE RESTAURANT, FOOD_ITEM, ORDERS;

SHOW INDEX FROM RESTAURANT;
SHOW INDEX FROM FOOD_ITEM;
SHOW INDEX FROM ORDERS;

-- ============================================================================
-- PHASE 3: AFTER INDEXING (Optimized Execution Plans)
-- ============================================================================
SELECT '=== PHASE 3: AFTER SECONDARY & FULLTEXT INDEXES ===' AS benchmark_stage;

-- Query B1 (After): Uses idx_rest_city_cuisine_active_rating
EXPLAIN ANALYZE
SELECT restaurant_id, restaurant_name, cuisine_type, city, rating, avg_prep_mins
FROM RESTAURANT
WHERE city = 'New York'
  AND cuisine_type = 'Italian'
  AND is_active = 1
  AND rating >= 4.50
ORDER BY rating DESC;

-- Query B2 (After): Uses idx_food_avail_veg_price
EXPLAIN ANALYZE
SELECT food_item_id, restaurant_id, item_name, price, is_veg
FROM FOOD_ITEM
WHERE is_available = 1
  AND is_veg = 1
  AND price BETWEEN 12.00 AND 13.50
ORDER BY price ASC
LIMIT 25;

-- Query B3 (After): Uses ft_food_name_desc FULLTEXT index
EXPLAIN ANALYZE
SELECT food_item_id, restaurant_id, item_name, price
FROM FOOD_ITEM
WHERE MATCH(item_name, description) AGAINST('+Truffle' IN BOOLEAN MODE)
  AND is_available = 1
ORDER BY price ASC;

-- Query B4 (After): Uses idx_orders_status_date_rest_amt (Covering Index)
EXPLAIN ANALYZE
SELECT restaurant_id, COUNT(*) AS order_cnt, ROUND(SUM(total_amount), 2) AS revenue
FROM ORDERS
WHERE order_status = 'DELIVERED'
  AND order_date BETWEEN '2026-09-01 00:00:00' AND '2026-11-30 23:59:59'
GROUP BY restaurant_id
ORDER BY revenue DESC
LIMIT 10;
