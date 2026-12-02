-- ============================================================================
-- Online Food Ordering System - Relational Schema (MySQL 8.0, 3NF)
-- Database: food_ordering_db
-- ============================================================================

DROP DATABASE IF EXISTS food_ordering_db;
CREATE DATABASE food_ordering_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE food_ordering_db;

-- 1. CUSTOMER
CREATE TABLE CUSTOMER (
    customer_id     INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    phone           VARCHAR(20)  NOT NULL UNIQUE,
    street_address  VARCHAR(200) NOT NULL,
    city            VARCHAR(60)  NOT NULL,
    postal_code     VARCHAR(12)  NOT NULL,
    registered_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active       TINYINT(1)   NOT NULL DEFAULT 1,
    CONSTRAINT chk_customer_active CHECK (is_active IN (0, 1))
) ENGINE=InnoDB;

-- 2. RESTAURANT
CREATE TABLE RESTAURANT (
    restaurant_id   INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_name VARCHAR(120) NOT NULL,
    cuisine_type    VARCHAR(60)  NOT NULL,
    city            VARCHAR(60)  NOT NULL,
    address         VARCHAR(200) NOT NULL,
    phone           VARCHAR(20)  NOT NULL,
    rating          DECIMAL(3,2) NOT NULL DEFAULT 4.00,
    avg_prep_mins   INT          NOT NULL DEFAULT 25,
    is_active       TINYINT(1)   NOT NULL DEFAULT 1,
    onboarded_at    DATE         NOT NULL,
    CONSTRAINT chk_restaurant_rating CHECK (rating >= 1.00 AND rating <= 5.00),
    CONSTRAINT chk_restaurant_prep   CHECK (avg_prep_mins BETWEEN 5 AND 120),
    CONSTRAINT chk_restaurant_active CHECK (is_active IN (0, 1))
) ENGINE=InnoDB;

-- 3. CATEGORY
CREATE TABLE CATEGORY (
    category_id     INT AUTO_INCREMENT PRIMARY KEY,
    category_name   VARCHAR(60)  NOT NULL UNIQUE,
    description     VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

-- 4. FOOD_ITEM
CREATE TABLE FOOD_ITEM (
    food_item_id    INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id   INT           NOT NULL,
    category_id     INT           NOT NULL,
    item_name       VARCHAR(120)  NOT NULL,
    description     VARCHAR(300)  NOT NULL,
    price           DECIMAL(10,2) NOT NULL,
    is_veg          TINYINT(1)    NOT NULL DEFAULT 0,
    is_available    TINYINT(1)    NOT NULL DEFAULT 1,
    created_at      DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_food_restaurant FOREIGN KEY (restaurant_id)
        REFERENCES RESTAURANT(restaurant_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_food_category   FOREIGN KEY (category_id)
        REFERENCES CATEGORY(category_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_food_price     CHECK (price > 0),
    CONSTRAINT chk_food_veg       CHECK (is_veg IN (0, 1)),
    CONSTRAINT chk_food_available CHECK (is_available IN (0, 1))
) ENGINE=InnoDB;

-- 5. ORDERS
CREATE TABLE ORDERS (
    order_id         INT AUTO_INCREMENT PRIMARY KEY,
    customer_id      INT           NOT NULL,
    restaurant_id    INT           NOT NULL,
    order_date       DATETIME      NOT NULL,
    order_status     ENUM('PLACED','CONFIRMED','PREPARING','OUT_FOR_DELIVERY','DELIVERED','CANCELLED')
                                   NOT NULL DEFAULT 'PLACED',
    delivery_address VARCHAR(255)  NOT NULL,
    subtotal_amount  DECIMAL(10,2) NOT NULL,
    tax_amount       DECIMAL(10,2) NOT NULL,
    delivery_fee     DECIMAL(10,2) NOT NULL,
    total_amount     DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_orders_customer   FOREIGN KEY (customer_id)
        REFERENCES CUSTOMER(customer_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_orders_restaurant FOREIGN KEY (restaurant_id)
        REFERENCES RESTAURANT(restaurant_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_orders_subtotal  CHECK (subtotal_amount >= 0),
    CONSTRAINT chk_orders_tax       CHECK (tax_amount >= 0),
    CONSTRAINT chk_orders_fee       CHECK (delivery_fee >= 0),
    CONSTRAINT chk_orders_total     CHECK (total_amount >= 0)
) ENGINE=InnoDB;

-- 6. ORDER_ITEM
CREATE TABLE ORDER_ITEM (
    order_item_id   INT AUTO_INCREMENT PRIMARY KEY,
    order_id        INT           NOT NULL,
    food_item_id    INT           NOT NULL,
    quantity        INT           NOT NULL,
    unit_price      DECIMAL(10,2) NOT NULL,
    line_total      DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_order_item_order FOREIGN KEY (order_id)
        REFERENCES ORDERS(order_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_order_item_food  FOREIGN KEY (food_item_id)
        REFERENCES FOOD_ITEM(food_item_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT uq_order_food       UNIQUE (order_id, food_item_id),
    CONSTRAINT chk_oi_quantity     CHECK (quantity > 0),
    CONSTRAINT chk_oi_unit_price   CHECK (unit_price > 0),
    CONSTRAINT chk_oi_line_total   CHECK (line_total >= 0)
) ENGINE=InnoDB;

-- 7. PAYMENT
CREATE TABLE PAYMENT (
    payment_id      INT AUTO_INCREMENT PRIMARY KEY,
    order_id        INT           NOT NULL UNIQUE,
    payment_method  ENUM('CARD','UPI','NET_BANKING','WALLET','COD') NOT NULL,
    payment_status  ENUM('PENDING','COMPLETED','FAILED','REFUNDED') NOT NULL DEFAULT 'PENDING',
    amount_paid     DECIMAL(10,2) NOT NULL,
    transaction_ref VARCHAR(64)   NOT NULL UNIQUE,
    paid_at         DATETIME      NULL,
    CONSTRAINT fk_payment_order FOREIGN KEY (order_id)
        REFERENCES ORDERS(order_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_payment_amount CHECK (amount_paid >= 0)
) ENGINE=InnoDB;

-- 8. DELIVERY
CREATE TABLE DELIVERY (
    delivery_id     INT AUTO_INCREMENT PRIMARY KEY,
    order_id        INT          NOT NULL UNIQUE,
    partner_name    VARCHAR(80)  NOT NULL,
    partner_phone   VARCHAR(20)  NOT NULL,
    delivery_status ENUM('ASSIGNED','PICKED_UP','IN_TRANSIT','DELIVERED','CANCELLED')
                                 NOT NULL DEFAULT 'ASSIGNED',
    assigned_at     DATETIME     NOT NULL,
    picked_up_at    DATETIME     NULL,
    delivered_at    DATETIME     NULL,
    distance_km     DECIMAL(5,2) NOT NULL,
    CONSTRAINT fk_delivery_order FOREIGN KEY (order_id)
        REFERENCES ORDERS(order_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_delivery_dist CHECK (distance_km > 0)
) ENGINE=InnoDB;
