-- CUSTOMER360 analytical SQL pack (SQLite; amounts stored as integer cents)
-- Q1 Executive sales KPIs (order-grain aggregation avoids item-count weighting)
WITH order_values AS (
 SELECT order_id,SUM(price_cents) order_total_cents FROM fact_order_items GROUP BY order_id
)
SELECT COUNT(DISTINCT o.order_id) orders,COUNT(DISTINCT c.customer_unique_id) customers,
       ROUND(SUM(v.order_total_cents)/100.0,2) item_revenue_brl,
       ROUND(AVG(v.order_total_cents)/100.0,2) avg_order_value_brl
FROM fact_orders o JOIN dim_customers c USING(customer_id)
JOIN order_values v USING(order_id);

-- Q2 Monthly revenue with previous month and change (LAG)
WITH m AS (
 SELECT d.year,d.month,d.month_name,SUM(i.price_cents)/100.0 revenue
 FROM fact_order_items i JOIN fact_orders o USING(order_id)
 JOIN dim_date d ON d.date_key=o.purchase_date_key GROUP BY d.year,d.month,d.month_name
)
SELECT *,LAG(revenue) OVER(ORDER BY year,month) previous_month_revenue,
       ROUND(revenue-LAG(revenue) OVER(ORDER BY year,month),2) revenue_change
FROM m ORDER BY year,month;

-- Q3 RFM input by customer identity (completed/delivered orders)
SELECT c.customer_unique_id, CAST(julianday('2018-10-18')-julianday(MAX(o.order_purchase_timestamp)) AS INTEGER) recency_days,
       COUNT(DISTINCT o.order_id) frequency, ROUND(SUM(i.price_cents)/100.0,2) monetary_brl
FROM fact_orders o JOIN dim_customers c USING(customer_id)
JOIN fact_order_items i USING(order_id) WHERE o.order_status='delivered'
GROUP BY c.customer_unique_id;

-- Q4 Category performance
SELECT COALESCE(p.product_category_name_english,'Uncategorized') category,
       COUNT(*) item_count,ROUND(SUM(i.price_cents)/100.0,2) item_revenue_brl
FROM fact_order_items i JOIN dim_products p USING(product_id)
GROUP BY category ORDER BY item_revenue_brl DESC;

-- Q5 State performance
SELECT c.customer_state,COUNT(DISTINCT o.order_id) orders,
       ROUND(SUM(i.price_cents)/100.0,2) item_revenue_brl
FROM fact_orders o JOIN dim_customers c USING(customer_id)
JOIN fact_order_items i USING(order_id)
GROUP BY c.customer_state ORDER BY item_revenue_brl DESC;

-- Q6 Review score and delivery performance
SELECT r.review_score,COUNT(DISTINCT r.order_id) reviewed_orders,
       ROUND(AVG(julianday(o.order_delivered_customer_date)-julianday(o.order_purchase_timestamp)),2) avg_delivery_days
FROM fact_reviews r JOIN fact_orders o USING(order_id)
WHERE o.order_delivered_customer_date IS NOT NULL GROUP BY r.review_score ORDER BY r.review_score;

-- Q7 Payment mix
SELECT payment_type,COUNT(*) payment_records,ROUND(SUM(payment_value_cents)/100.0,2) payment_value_brl
FROM fact_payments GROUP BY payment_type ORDER BY payment_value_cents DESC;
