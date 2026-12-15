# CUSTOMER360 — HCLTech Project Report

## Executive summary
CUSTOMER360 is a retail/e-commerce RFM segmentation and revenue-intelligence project using the Brazilian E-Commerce Public Dataset by Olist.

## Assignment alignment
The uploaded ABES workbook confirms Project No. 2 — Customer Segmentation using RFM. Focus: Python RFM scoring, SQL NTILE and aggregates, Power BI segment visuals. Test cases: one-order customers, refunds, ties and empty segments. Acceptance: at least four segments, a 20-customer hand-check, and segment size/revenue in the dashboard.

## RFM methodology
Customer grain: `customer_unique_id`; delivered orders only; Frequency is distinct delivered orders; Monetary is item-price sum excluding freight; Recency uses the historical snapshot in the source export. Scores use average percentile ranks and preserve ties. Six segments are generated: Champions, At Risk, Loyal Customers, Recent Customers, Potential Loyalists and Hibernating (Promising Customers fallback).

## Re-scored results
The supplied customer-level export contains 93,358 customer identities and Frequency sums to 96,478 delivered orders. Delivered-order item-price revenue is R$13,221,498.11. Segment counts and revenue are in `reports/rfm/segment_summary.csv`.

| Hibernating | 36,392 |
| Recent Customers | 36,118 |
| Potential Loyalists | 18,047 |
| At Risk | 997 |
| Champions | 931 |
| Loyal Customers | 873 |

## Included assets
Python source, notebook, SQLite SQL, Oracle SQL templates, Streamlit dashboard source, ER/architecture diagrams, RFM CSV outputs, DAX guidance, technical specifications, existing PDF reports, presentation, test source and submission documentation.

## Limitations and external verification
The uploaded source ZIP did not include raw Olist CSVs or the SQLite database; transaction-level pipeline was not rerun. The 20-row sample is not an independent raw-transaction hand audit. Oracle templates are not Oracle-executed. The repository ZIP contains no Power BI `.pbix` file; only a PDF export and guide. A separate Excel analysis workbook and recorded demo video are absent. Final package changes have not been pushed to GitHub by this packaging step.

Item-price revenue is not net revenue, profit or payment collections. Olist does not provide complete refund, promotion, cost, inventory or fraud-label data.
