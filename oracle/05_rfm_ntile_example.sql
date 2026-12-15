-- Oracle RFM analytic bucketing example. Template only; not Oracle-executed.
-- NTILE(5) can split ties; use CUME_DIST for tie-preserving scoring where required.
WITH rfm_base AS (
 SELECT c.customer_unique_id, TRUNC(MAX(o.order_purchase_timestamp)) last_purchase_date,
        COUNT(DISTINCT o.order_id) frequency, SUM(i.price_cents) monetary_cents
 FROM fact_orders o JOIN dim_customers c ON c.customer_id=o.customer_id
 JOIN fact_order_items i ON i.order_id=o.order_id
 WHERE o.order_status='delivered'
 GROUP BY c.customer_unique_id
),
rfm_recency AS (
 SELECT b.*, TRUNC(DATE '2018-08-30')-b.last_purchase_date recency_days
 FROM rfm_base b
)
SELECT customer_unique_id, recency_days, frequency, monetary_cents,
       NTILE(5) OVER (ORDER BY recency_days DESC) r_score_ntile,
       NTILE(5) OVER (ORDER BY frequency ASC) f_score_ntile,
       NTILE(5) OVER (ORDER BY monetary_cents ASC) m_score_ntile
FROM rfm_recency;

-- Tie-preserving alternative:
-- CEIL(CUME_DIST() OVER (ORDER BY frequency) * 5)
-- Recency direction: 6 - CEIL(CUME_DIST() OVER (ORDER BY recency_days) * 5).
