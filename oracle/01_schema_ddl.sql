-- CUSTOMER360 Oracle-compatible DDL template
-- Not executed against an Oracle instance. Validate schema names and privileges before use.
CREATE TABLE dim_customers (
  customer_id VARCHAR2(64) PRIMARY KEY,
  customer_unique_id VARCHAR2(64) NOT NULL,
  customer_zip_code_prefix VARCHAR2(10),
  customer_city VARCHAR2(120),
  customer_state VARCHAR2(10)
);
CREATE TABLE dim_products (
  product_id VARCHAR2(64) PRIMARY KEY,
  product_category_name VARCHAR2(120),
  product_category_name_english VARCHAR2(120),
  product_name_length NUMBER(10),
  product_description_length NUMBER(10),
  product_photos_qty NUMBER(10),
  product_weight_g NUMBER(12),
  product_length_cm NUMBER(12),
  product_height_cm NUMBER(12),
  product_width_cm NUMBER(12)
);
CREATE TABLE dim_sellers (
  seller_id VARCHAR2(64) PRIMARY KEY,
  seller_zip_code_prefix VARCHAR2(10),
  seller_city VARCHAR2(120),
  seller_state VARCHAR2(10)
);
CREATE TABLE dim_date (
  date_key NUMBER(8) PRIMARY KEY,
  full_date DATE NOT NULL UNIQUE,
  year NUMBER(4) NOT NULL,
  quarter NUMBER(1) NOT NULL,
  month NUMBER(2) NOT NULL,
  month_name VARCHAR2(20),
  day NUMBER(2),
  day_of_week NUMBER(1),
  day_name VARCHAR2(20),
  is_weekend NUMBER(1) CHECK (is_weekend IN (0,1))
);
CREATE TABLE fact_orders (
  order_id VARCHAR2(64) PRIMARY KEY,
  customer_id VARCHAR2(64) NOT NULL REFERENCES dim_customers(customer_id),
  order_status VARCHAR2(40) NOT NULL,
  order_purchase_timestamp TIMESTAMP,
  order_approved_at TIMESTAMP,
  order_delivered_carrier_date TIMESTAMP,
  order_delivered_customer_date TIMESTAMP,
  order_estimated_delivery_date TIMESTAMP,
  purchase_date_key NUMBER(8) REFERENCES dim_date(date_key),
  approval_date_key NUMBER(8) REFERENCES dim_date(date_key),
  carrier_date_key NUMBER(8) REFERENCES dim_date(date_key),
  delivery_date_key NUMBER(8) REFERENCES dim_date(date_key),
  estimated_delivery_date_key NUMBER(8) REFERENCES dim_date(date_key)
);
CREATE TABLE fact_order_items (
  order_id VARCHAR2(64) NOT NULL REFERENCES fact_orders(order_id),
  order_item_id NUMBER(10) NOT NULL,
  product_id VARCHAR2(64) NOT NULL REFERENCES dim_products(product_id),
  seller_id VARCHAR2(64) NOT NULL REFERENCES dim_sellers(seller_id),
  shipping_limit_date TIMESTAMP,
  price_cents NUMBER(19) NOT NULL CHECK (price_cents >= 0),
  freight_value_cents NUMBER(19) NOT NULL CHECK (freight_value_cents >= 0),
  CONSTRAINT pk_fact_order_items PRIMARY KEY(order_id, order_item_id)
);
CREATE TABLE fact_payments (
  order_id VARCHAR2(64) NOT NULL REFERENCES fact_orders(order_id),
  payment_sequential NUMBER(10) NOT NULL,
  payment_type VARCHAR2(40),
  payment_installments NUMBER(10),
  payment_value_cents NUMBER(19) NOT NULL CHECK (payment_value_cents >= 0),
  CONSTRAINT pk_fact_payments PRIMARY KEY(order_id, payment_sequential)
);
CREATE TABLE fact_reviews (
  review_id VARCHAR2(64) NOT NULL,
  order_id VARCHAR2(64) NOT NULL REFERENCES fact_orders(order_id),
  review_score NUMBER(1) CHECK (review_score BETWEEN 1 AND 5),
  review_comment_title VARCHAR2(4000),
  review_comment_message VARCHAR2(4000),
  review_creation_date TIMESTAMP,
  review_answer_timestamp TIMESTAMP,
  CONSTRAINT pk_fact_reviews PRIMARY KEY(review_id, order_id)
);
