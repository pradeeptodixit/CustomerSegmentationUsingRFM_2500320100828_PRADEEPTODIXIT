# CUSTOMER360 — Final Project Report

## Executive summary
CUSTOMER360 integrates the Olist Brazilian e-commerce dataset into a source-preserving SQLite staging layer and a typed curated analytical layer. Python and SQL are used for data engineering and analysis, with Excel, Power BI and Streamlit serving as presentation routes.

## Dataset and processing
Nine original CSVs represent 569,774 staging records in total. The curated database contains 99,441 customers, 32,951 products, 3,095 sellers, 19,015 postal-prefix geolocation aggregates, 1,314 calendar dates, 99,441 orders, 112,650 order items, 103,886 payment records and 99,224 review records. The data-quality register contains 444 recorded exceptions. Source CSVs and staging tables are preserved.

## Headline findings
- 99,441 orders; 96,478 delivered orders.
- 96,096 unique customer identities in the customer dimension.
- Item-price revenue: R$13,591,643.70.
- Freight total: R$2,251,909.54.
- Average item revenue per delivered order: R$137.04.
- Average review score: 4.086 out of 5.
- Delivered orders later than estimated date: 7,826 (8.11%).
- Mean elapsed time from purchase to delivery among delivered orders with timestamps: 12.56 days.
- RFM model covers 93,358 identities with delivered purchases: Champions 14,930; Loyal Customers 22,413; Recent Customers 22,413; Needs Attention 18,552; At Risk 15,050.
- 207 product pairs occur together in at least two orders under the distinct-product-per-order method.

## Interpretation cautions
Item-price revenue is not net revenue, profit, or payment collections. Freight is separate. The Olist source does not include explicit product returns/refunds, discounts/promotions, costs, inventory, fraud labels or campaign exposures. No conclusion about discount effectiveness, fraud prevalence, returns rate or profitability can be drawn from this dataset. Basket associations are descriptive co-occurrences, not causal recommendations. RFM segment labels are heuristic quantile-based groupings.

## Validation
The curated load reconciled the expected dimension/fact row counts, passed SQLite integrity_check and returned no foreign_key_check rows. The automated pytest suite passed 8 tests in the build environment. The local Windows environment should rerun the documented test command after installing requirements.

## Licence
Dataset attribution and CC BY-NC-SA 4.0 conditions apply. Review the original dataset licence before redistribution or commercial use.
