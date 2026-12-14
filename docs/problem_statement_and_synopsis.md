# CUSTOMER360 — Problem Definition and Project Synopsis

## Problem statement
E-commerce businesses generate large volumes of customer, order, product, payment and review data, but these records are often stored in separate operational tables and are difficult to interpret together. Without integrated analysis, decision-makers may struggle to identify valuable customer groups, understand revenue drivers, evaluate delivery performance and detect changes in customer satisfaction. CUSTOMER360 consolidates the Olist Brazilian e-commerce dataset into an analytical model and uses Python, SQL, Excel and Power BI to convert it into reproducible customer and revenue insights.

## Measurable objectives
1. Integrate and reconcile all nine source datasets, preserving 569,774 staging records and documenting all transformation exceptions.
2. Build a relational curated layer with dimensions, facts, date intelligence and validated primary/foreign-key relationships.
3. Calculate sales, customer, product, payment, review and delivery KPIs, including RFM customer segments and market-basket co-occurrence metrics.
4. Deliver reproducible Python/SQL analysis, an interactive dashboard, an Excel analysis workbook, automated tests and complete technical documentation.

## Business questions
1. How do order volume and item revenue change over time?
2. Which customer segments contribute the most customers and item revenue?
3. Which product categories and products are associated with the greatest item revenue?
4. How do delivery duration and estimated-date performance vary across orders and regions?
5. How do review scores and payment methods vary across customers, products and orders?

## One-page synopsis

### Problem
The Olist dataset contains linked information about customers, orders, items, payments, reviews, products, sellers and postal-code geolocation. An integrated analytical view is needed to understand revenue performance, customer behaviour and operational outcomes.

### Objectives
- Build a reliable staging-to-curated data pipeline.
- Develop customer RFM segmentation and product co-purchase analysis.
- Measure sales, product, payment, review and delivery performance.
- Present evidence-based findings through Power BI, Excel and Python outputs.

### Scope
**In scope:** source profiling, quality auditing, SQLite modelling, data transformation, SQL analysis, RFM, basket co-occurrence, revenue and delivery KPIs, visualizations, dashboard assets, tests and documentation.

**Out of scope:** actual returns/refunds, discounts/promotions, fraud, loan/credit risk, inventory, costs/profit, marketing campaign attribution and customer demographics not present in the source. These must not be inferred or fabricated.

### Data source
Brazilian E-Commerce Public Dataset by Olist (Kaggle). The supplied files contain nine CSV tables. The dataset is licensed CC BY-NC-SA 4.0; attribution is required, adaptations are share-alike, and commercial use is not permitted under this licence. Verify the dataset's current licence terms before redistribution.

### Tools
Python (pandas, NumPy, Matplotlib, scikit-learn where justified), SQLite, SQL, Excel/Power Query, Power BI Desktop, Jupyter Notebook, Streamlit and Git.

### Deliverables
Source CSVs and audit trail; SQLite staging and curated database; Python ETL and analytics scripts; SQL schema/query pack; data dictionary; RFM and basket outputs; KPI JSON; charts; Jupyter notebook; Excel workbook; Streamlit dashboard; Power BI model/DAX/report guide; tests; README and final report.

### Six-week plan

| Week | Activities | Evidence |
|---|---|---|
| 1 | Dataset understanding, problem definition, synopsis, SRS, data dictionary | Approved documentation |
| 2 | Profiling, cleaning rules, staging database, schema design | Audit reports and SQLite staging |
| 3 | Curated dimensions/facts, date dimension, quality issue tracking | Populated star schema and validation |
| 4 | SQL, Python EDA, RFM and basket analysis | Query exports, KPIs and charts |
| 5 | Power BI, Excel and Streamlit dashboards | Interactive reports and workbook |
| 6 | Testing, interpretation, documentation and presentation | Final tested project package |

### Expected outcome
A reproducible customer and revenue intelligence solution that joins source-preserving data engineering with practical e-commerce analytics. Findings will be traceable to the supplied dataset, and unsupported business areas will be clearly identified as data limitations.

## Software Requirements Specification (SRS)

### 1. Introduction
This SRS defines CUSTOMER360, a local analytical system for integrating and analysing the Olist public e-commerce dataset.

### 2. Overall description
**Users:** student developer, academic evaluator, business analyst and dashboard viewer.
**Assumptions:** the nine supplied CSV files are authentic copies of the Olist dataset; source values and identifiers are retained; revenue means sum of item prices unless explicitly labelled otherwise.
**Constraints:** SQLite is the local analytical database; source data has no explicit returns/refunds/discount/fraud fields; source timestamps are not assigned an assumed timezone; Olist CC BY-NC-SA 4.0 conditions apply.

### 3. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR1 | Profile all nine source CSV files and report row/column counts | High |
| FR2 | Preserve immutable source and staging data | Critical |
| FR3 | Build curated dimensions, facts and date dimension | Critical |
| FR4 | Convert monetary values to integer cents using Decimal-safe conversion | Critical |
| FR5 | Record quality exceptions without silently deleting or rewriting records | High |
| FR6 | Calculate sales and operational KPIs with SQL and Python | High |
| FR7 | Calculate RFM scores and customer segments | High |
| FR8 | Calculate product-pair support, confidence and lift for basket exploration | Medium |
| FR9 | Export analytical query results, KPI JSON and charts | High |
| FR10 | Provide interactive filtering in Streamlit and Power BI | High |
| FR11 | Provide Excel-ready analytical workbook | Medium |
| FR12 | Run automated integrity, key, range and reconciliation tests | Critical |

### 4. Non-functional requirements

| ID | Requirement | Measurement |
|---|---|---|
| NFR1 | Reproducibility | Same input/database produces matching row counts and KPI outputs |
| NFR2 | Data integrity | SQLite integrity_check returns `ok`; foreign_key_check returns zero rows |
| NFR3 | Traceability | Every documented exception includes source table, key, rule and observed value |
| NFR4 | Precision | Monetary conversions use Decimal and integer cents; no binary-float rounding |
| NFR5 | Maintainability | Scripts separated by pipeline stage and documented |
| NFR6 | Portability | Runs locally on Python 3.10+ with listed dependencies |
| NFR7 | Usability | Dashboard filters update displayed KPIs and charts |
| NFR8 | Privacy | Processing is local; no credentials or private data required |

### 5. Data requirements
Nine source CSVs: customers, geolocation, orders, order items, payments, reviews, products, sellers and category translation. The staging layer preserves text source values; curated facts and dimensions use typed columns. Money is stored in integer cents. The date dimension spans 2016-09-04 to 2020-04-09.

### 6. Acceptance criteria
- All nine staging row counts reconcile to 569,774 total records.
- Curated table counts reconcile to source-derived expected counts.
- No primary-key duplicates or foreign-key violations.
- Monetary totals reconcile between Python and SQL.
- RFM and basket outputs are reproducible.
- Dashboard filters work and clearly state the source.
- All automated tests pass and all known limitations are documented.
