-- CUSTOMER360 Oracle query examples
-- Q1 segment counts: run against a scored RFM table/view after Python scoring.
SELECT segment, COUNT(*) AS customer_count
FROM rfm_customer_segments
GROUP BY segment
ORDER BY customer_count DESC;

-- Q2 revenue by segment
SELECT segment, SUM(monetary_cents)/100 AS item_revenue_brl
FROM rfm_customer_segments
GROUP BY segment
ORDER BY item_revenue_brl DESC;

-- Q3 customer rank by monetary value
SELECT customer_unique_id, monetary_cents,
       DENSE_RANK() OVER (ORDER BY monetary_cents DESC) AS monetary_rank
FROM rfm_customer_segments;

-- Q4 month-over-month revenue using LAG
WITH monthly AS (
  SELECT TRUNC(o.order_purchase_timestamp,'MM') AS month_start,
         SUM(i.price_cents)/100 AS item_revenue_brl
  FROM fact_orders o JOIN fact_order_items i ON i.order_id=o.order_id
  GROUP BY TRUNC(o.order_purchase_timestamp,'MM')
)
SELECT month_start, item_revenue_brl,
       LAG(item_revenue_brl) OVER (ORDER BY month_start) AS prior_month_revenue
FROM monthly ORDER BY month_start;

-- Q5 category revenue
SELECT NVL(p.product_category_name_english,'Uncategorized') AS category,
       SUM(i.price_cents)/100 AS item_revenue_brl
FROM fact_order_items i JOIN dim_products p ON p.product_id=i.product_id
GROUP BY NVL(p.product_category_name_english,'Uncategorized')
ORDER BY item_revenue_brl DESC;
