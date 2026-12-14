# CUSTOMER360 — Curated Schema Specification

Version: 1.0
Date: 2026-12-12

## 1. Architecture

The curated layer will be created alongside the existing staging
layer in customer360.db.

Existing staging tables must remain unchanged.

## 2. Dimension tables

### dim_customers
Primary key: customer_id

Columns:
- customer_id TEXT
- customer_unique_id TEXT
- customer_zip_code_prefix TEXT
- customer_city TEXT
- customer_state TEXT

### dim_products
Primary key: product_id

Columns:
- product_id TEXT
- product_category_name TEXT NULL
- product_category_name_english TEXT NULL
- product_name_length INTEGER NULL
- product_description_length INTEGER NULL
- product_photos_qty INTEGER NULL
- product_weight_g INTEGER NULL
- product_length_cm INTEGER NULL
- product_height_cm INTEGER NULL
- product_width_cm INTEGER NULL

The source spelling product_name_lenght remains unchanged
in staging. The curated layer uses product_name_length.

### dim_sellers
Primary key: seller_id

Columns:
- seller_id TEXT
- seller_zip_code_prefix TEXT
- seller_city TEXT
- seller_state TEXT

### dim_geolocation
Primary key: geolocation_zip_code_prefix

Columns:
- geolocation_zip_code_prefix TEXT
- primary_city TEXT NULL
- primary_state TEXT NULL
- latitude_median REAL NULL
- longitude_median REAL NULL
- record_count INTEGER
- valid_coordinate_count INTEGER
- anomaly_count INTEGER
- distinct_city_count INTEGER
- distinct_state_count INTEGER

### dim_date
Primary key: date_key INTEGER

Columns:
- date_key INTEGER (YYYYMMDD)
- full_date TEXT
- year INTEGER
- quarter INTEGER
- month INTEGER
- month_name TEXT
- day INTEGER
- day_of_week INTEGER
- day_name TEXT
- is_weekend INTEGER

One row per calendar date. Date records will be generated
from the relevant source date range.

## 3. Fact tables

### fact_orders
Primary key: order_id

Columns:
- order_id TEXT
- customer_id TEXT
- order_status TEXT
- order_purchase_timestamp TEXT
- order_approved_at TEXT NULL
- order_delivered_carrier_date TEXT NULL
- order_delivered_customer_date TEXT NULL
- order_estimated_delivery_date TEXT
- purchase_date_key INTEGER
- approval_date_key INTEGER NULL
- carrier_date_key INTEGER NULL
- delivery_date_key INTEGER NULL
- estimated_delivery_date_key INTEGER

Foreign keys:
- customer_id -> dim_customers.customer_id
- date keys -> dim_date.date_key

### fact_order_items
Composite primary key:
(order_id, order_item_id)

Columns:
- order_id TEXT
- order_item_id INTEGER
- product_id TEXT
- seller_id TEXT
- shipping_limit_date TEXT
- price_cents INTEGER
- freight_value_cents INTEGER

Foreign keys:
- order_id -> fact_orders.order_id
- product_id -> dim_products.product_id
- seller_id -> dim_sellers.seller_id

### fact_payments
Composite primary key:
(order_id, payment_sequential)

Columns:
- order_id TEXT
- payment_sequential INTEGER
- payment_type TEXT
- payment_installments INTEGER
- payment_value_cents INTEGER

Foreign key:
- order_id -> fact_orders.order_id

### fact_reviews
Composite primary key:
(review_id, order_id)

Columns:
- review_id TEXT
- order_id TEXT
- review_score INTEGER
- review_comment_title TEXT NULL
- review_comment_message TEXT NULL
- review_creation_date TEXT
- review_answer_timestamp TEXT

Foreign key:
- order_id -> fact_orders.order_id

## 4. Data quality table

### data_quality_issues

Primary key: issue_id INTEGER

Columns:
- issue_id INTEGER
- source_table TEXT
- record_key TEXT
- rule_code TEXT
- severity TEXT
- observed_value TEXT NULL
- issue_description TEXT

This table records detected exceptions without changing
or deleting source records.

## 5. Data type and transformation rules

- IDs: TEXT.
- ZIP/postal prefixes: TEXT.
- Monetary amounts: INTEGER cents.
- Counts and quantities: INTEGER.
- Coordinates: REAL, nullable.
- Source timestamps: TEXT, nullable where appropriate.
- Missing values: SQL NULL.
- Monetary conversion: Python Decimal arithmetic.
- No automatic correction or imputation.

## 6. Referential integrity

Foreign keys will be enabled during curated-layer creation.

All relationships must be validated before insertion.
Curated row counts and key uniqueness must be verified.

The nine staging tables must not be altered.

## 7. Implementation sequence

1. Create curated tables.
2. Populate dimensions.
3. Populate fact tables.
4. Generate date dimension.
5. Record quality exceptions.
6. Validate keys and foreign keys.
7. Reconcile row counts and financial totals.
8. Run SQLite integrity checks.

No existing staging table may be dropped, renamed,
or overwritten.

## 10. Postal Prefix Referential Integrity

The postal-prefix audit identified unmatched geographic lookup references:

| Entity | Affected Records | Distinct Unmatched Prefixes |
|---|---:|---:|
| Customers | 278 | 157 |
| Sellers | 7 | 7 |

### Design decisions

1. Customer and seller postal prefixes are not enforced as foreign keys to `dim_geolocation`.
2. All customer and seller records are retained.
3. Geographic enrichment uses LEFT JOIN operations.
4. Missing geographic matches produce NULL geographic attributes.
5. Unmatched prefixes are recorded in `data_quality_issues` once per entity and prefix, with the affected record count documented.
6. Original staging records and postal-prefix values remain unchanged.

The absence of a geographic lookup match is treated as a data-quality exception, not as proof of an invalid customer or seller record.


## 11. Date Dimension Coverage

A complete date-range audit was performed across all eight source timestamp columns.

| Attribute | Result |
|---|---|
| Earliest source date | 2016-09-04 |
| Latest source date | 2020-04-09 |
| Inclusive calendar days | 1,314 |
| Timestamp columns audited | 8 |

### Design decisions

1. `dim_date` contains one row for every calendar day from 2016-09-04 through 2020-04-09, inclusive.
2. The date dimension contains 1,314 rows.
3. `date_key` uses the integer YYYYMMDD format.
4. Missing source timestamps produce NULL date foreign keys.
5. `fact_orders` references purchase, approval, carrier, delivery and estimated-delivery dates.
6. `fact_order_items` references the shipping-limit date.
7. `fact_reviews` references review-creation and review-answer dates.
8. All date relationships use `dim_date.date_key` as the referenced primary key.


## 12. Curated Relational Integrity

### Primary keys

- dim_customers: customer_id
- dim_products: product_id
- dim_sellers: seller_id
- dim_geolocation: geolocation_zip_code_prefix
- dim_date: date_key
- fact_orders: order_id
- fact_order_items: (order_id, order_item_id)
- fact_payments: (order_id, payment_sequential)
- fact_reviews: (review_id, order_id)
- data_quality_issues: issue_id

### Foreign keys

- fact_orders.customer_id references dim_customers.customer_id.
- fact_orders date keys reference dim_date.date_key.
- fact_order_items.order_id references fact_orders.order_id.
- fact_order_items.product_id references dim_products.product_id.
- fact_order_items.seller_id references dim_sellers.seller_id.
- fact_order_items.shipping_limit_date_key references dim_date.date_key.
- fact_payments.order_id references fact_orders.order_id.
- fact_reviews.order_id references fact_orders.order_id.
- fact_reviews review date keys reference dim_date.date_key.

### Exceptions and preservation

1. No postal-prefix foreign keys are enforced for customers or sellers.
2. Product category translation is optional; unmatched categories are retained.
3. Nullable source dates produce nullable date keys.
4. data_quality_issues has no polymorphic foreign key.
5. Composite keys are used wherever source identifiers are not independently unique.
6. Staging tables remain unchanged and are never dropped or overwritten during curated-layer creation.
