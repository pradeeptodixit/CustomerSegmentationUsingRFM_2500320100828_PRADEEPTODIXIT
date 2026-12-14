# Power BI Model and Report Guide

## Load data
1. Open Power BI Desktop → Get Data → SQLite database (or use the curated CSV exports if your Desktop connector does not expose SQLite).
2. Select `data/processed/customer360.db` and load dimensions/facts: dim_customers, dim_products, dim_sellers, dim_geolocation, dim_date, fact_orders, fact_order_items, fact_payments, fact_reviews.
3. In Model view, confirm one-to-many relationships from dimensions to facts. Keep date relationships inactive except the primary purchase-date relationship where multiple date roles exist; use USERELATIONSHIP in measures for alternate date roles.
4. Mark dim_date as the date table using full_date.
5. Set cents columns to Whole Number; create currency measures by dividing cents by 100.

## Suggested DAX measures
```DAX
Orders = DISTINCTCOUNT(fact_orders[order_id])
Customers = DISTINCTCOUNT(dim_customers[customer_unique_id])
Items Sold = COUNTROWS(fact_order_items)
Item Revenue BRL = DIVIDE(SUM(fact_order_items[price_cents]), 100)
Freight BRL = DIVIDE(SUM(fact_order_items[freight_value_cents]), 100)
Average Order Value BRL = DIVIDE([Item Revenue BRL], [Orders])
Average Review Score = AVERAGE(fact_reviews[review_score])
Delivered Orders = CALCULATE([Orders], fact_orders[order_status] = "delivered")
Late Delivered Orders =
CALCULATE(COUNTROWS(FILTER(fact_orders,
 fact_orders[order_status]="delivered" &&
 fact_orders[order_delivered_customer_date] > fact_orders[order_estimated_delivery_date])))
Late Delivery Rate = DIVIDE([Late Delivered Orders], [Delivered Orders])
```

## Three-page report
**Overview:** KPI cards for orders, customers, item revenue, AOV; monthly revenue line chart; order status bar chart; date and state slicers.
**Customer & Product:** RFM segment bar chart, customer state map/bar, category revenue bar, product detail table; segment and category slicers.
**Delivery & Satisfaction:** delivered vs estimated delivery, delivery duration distribution, review score chart, seller/state drill-through. Note this is not a returns/refunds report because Olist does not provide return/refund fields.

Use a restrained navy/white palette, one accent colour, consistent units, readable axis labels, descriptive titles and accessible contrast.
