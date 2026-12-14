-- CUSTOMER360 Oracle analytical views (template)
CREATE OR REPLACE VIEW vw_rfm_customer_base AS
SELECT c.customer_unique_id,
       TRUNC(MAX(o.order_purchase_timestamp)) AS last_purchase_date,
       COUNT(DISTINCT o.order_id) AS frequency,
       SUM(i.price_cents) AS monetary_cents
FROM fact_orders o
JOIN dim_customers c ON c.customer_id=o.customer_id
JOIN fact_order_items i ON i.order_id=o.order_id
WHERE o.order_status='delivered'
GROUP BY c.customer_unique_id;

CREATE OR REPLACE VIEW vw_segment_revenue_base AS
SELECT c.customer_unique_id,
       COUNT(DISTINCT o.order_id) AS frequency,
       SUM(i.price_cents)/100 AS item_revenue_brl
FROM fact_orders o
JOIN dim_customers c ON c.customer_id=o.customer_id
JOIN fact_order_items i ON i.order_id=o.order_id
WHERE o.order_status='delivered'
GROUP BY c.customer_unique_id;
