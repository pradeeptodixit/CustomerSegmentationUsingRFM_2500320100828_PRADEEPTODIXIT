# CUSTOMER360 Data Dictionary

The source-preserving staging tables retain source field names and TEXT values. Curated tables apply types and transformations.

| Table | Column | Type | Description / rule |
|---|---|---|---|
| customers | customer_id | TEXT | Order-level customer identifier; unique |
| customers | customer_unique_id | TEXT | Customer identity across orders; not interchangeable with customer_id |
| customers | customer_zip_code_prefix | TEXT | Brazilian postal prefix; retain leading zeros |
| customers | customer_city | TEXT | Source city |
| customers | customer_state | TEXT | State abbreviation |
| orders | order_id | TEXT | Unique order identifier |
| orders | customer_id | TEXT | References customers.customer_id |
| orders | order_status | TEXT | Source order status; preserve all categories |
| orders | order_purchase_timestamp | DATETIME text | Purchase timestamp |
| orders | order_approved_at | DATETIME nullable | Approval timestamp |
| orders | order_delivered_carrier_date | DATETIME nullable | Carrier handoff timestamp |
| orders | order_delivered_customer_date | DATETIME nullable | Customer delivery timestamp |
| orders | order_estimated_delivery_date | DATETIME | Estimated delivery timestamp |
| order_items | order_id | TEXT | Parent order identifier |
| order_items | order_item_id | INTEGER | Item sequence within order |
| order_items | product_id | TEXT | Product identifier |
| order_items | seller_id | TEXT | Seller identifier |
| order_items | shipping_limit_date | DATETIME | Shipping deadline |
| order_items | price | DECIMAL(2) | Item price in BRL; curated as integer cents |
| order_items | freight_value | DECIMAL(2) | Freight amount in BRL; curated as integer cents |
| payments | order_id | TEXT | Parent order identifier |
| payments | payment_sequential | INTEGER | Payment sequence |
| payments | payment_type | TEXT | Source payment method |
| payments | payment_installments | INTEGER | Installment count; preserve source zero values |
| payments | payment_value | DECIMAL(2) | Payment amount in BRL; curated as integer cents |
| reviews | review_id | TEXT | Review identifier; not unique alone |
| reviews | order_id | TEXT | Order identifier; composite review key |
| reviews | review_score | INTEGER | Integer score from 1 to 5 |
| reviews | review_comment_title | TEXT nullable | Optional title |
| reviews | review_comment_message | TEXT nullable | Optional review text |
| reviews | review_creation_date | DATETIME | Review creation timestamp |
| reviews | review_answer_timestamp | DATETIME | Review response timestamp |
| products | product_id | TEXT | Unique product identifier |
| products | product_category_name | TEXT nullable | Original Portuguese category |
| products | product_name_lenght | INTEGER nullable | Source spelling retained in staging |
| products | product_description_lenght | INTEGER nullable | Source spelling retained in staging |
| products | product_photos_qty | INTEGER nullable | Photo count |
| products | product_weight_g | INTEGER nullable | Weight in grams |
| products | product_length_cm | INTEGER nullable | Length in centimetres |
| products | product_height_cm | INTEGER nullable | Height in centimetres |
| products | product_width_cm | INTEGER nullable | Width in centimetres |
| sellers | seller_id | TEXT | Unique seller identifier |
| sellers | seller_zip_code_prefix | TEXT | Postal prefix |
| sellers | seller_city | TEXT | Source city |
| sellers | seller_state | TEXT | State abbreviation |
| geolocation | geolocation_zip_code_prefix | TEXT | Aggregated postal prefix key |
| geolocation | latitude_median / longitude_median | REAL nullable | Median valid coordinates; four prefixes have no valid pair |
| geolocation | record_count | INTEGER | Raw records represented by prefix |
| geolocation | valid_coordinate_count | INTEGER | Coordinates passing broad Brazil bounds |
| geolocation | anomaly_count | INTEGER | Records excluded from coordinate aggregation |
| categories | product_category_name | TEXT | Original category key |
| categories | product_category_name_english | TEXT | Available English translation |
