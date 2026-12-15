# CUSTOMER360 — Intelligent Customer Segmentation & Revenue Intelligence

**Selected assignment:** Project No. 2 — Customer Segmentation using RFM
**Domain:** Retail and e-commerce
**Owner:** Pradeepto Dixit
**Repository:** https://github.com/pradeeptodixit/CustomerSegmentationUsingRFM_2500320100828_PRADEEPTODIXIT

CUSTOMER360 analyses the Brazilian E-Commerce Public Dataset by Olist using Python, SQLite/SQL, RFM scoring and dashboard/report assets.

## Main assets
- `src/` — profiling, ingestion, quality and RFM scripts.
- `CUSTOMER360_Analysis.ipynb` — analytical notebook.
- `sql/` — SQLite schema and queries.
- `oracle/` — Oracle-compatible DDL, loading outline, views, queries and NTILE example templates (**not Oracle-executed**).
- `app/streamlit_app.py` — database-backed executive dashboard source.
- `app/rfm_dashboard.py` — standalone interactive RFM dashboard using committed RFM exports (filters, KPIs, segment charts and customer detail).
- `diagrams/` — architecture and ER assets.
- `reports/rfm/` — customer RFM export, segment summary, 20-customer sample, run report and formatted Excel analysis workbook.
- `reports/`, `presentation/`, `docs/`, `tests/`, `submission/` — reports, slides, documentation, tests and traceability.

## RFM rescore from supplied customer-level export
93,358 customer identities; Frequency sum 96,478 delivered orders; six non-empty segments; delivered-order item-price revenue R$13,221,498.11. Average percentile ranks ensure equal values receive equal scores. See `docs/RFM_METHODOLOGY_AND_VALIDATION.md`.

The 20-customer sample was independently reconciled against the original local SQLite database: all 20 records passed. The raw Olist CSVs and SQLite database are intentionally excluded from this public source package. Full transaction-level ETL and database-dependent tests require the original local data and database.

## Dashboard/platform status
A standalone interactive Streamlit RFM dashboard and a Power BI PDF report export are included. Run the RFM dashboard with `python -m streamlit run app/rfm_dashboard.py`. The uploaded repository ZIP does not contain a Power BI `.pbix` file or a separate Excel analysis workbook. Oracle scripts are templates and have not been executed. A demo-video script is included, but no recorded video is included.

## Limitations
The Olist source does not provide complete returns/refunds, discounts/promotions, costs/profit, marketing attribution, inventory or fraud labels. Cancelled orders are not treated as refunds. Item-price revenue is not net revenue or profit.

## Local run
With the original local database and data present:
```powershell
.\.venv\Scripts\python.exe src\build_rfm_analysis.py
.\.venv\Scripts\python.exe -m pytest tests\test_rfm_scoring.py -q
```
Database-dependent tests require `data/processed/customer360.db`, not included in this source-only archive.

Dataset attribution: Brazilian E-Commerce Public Dataset by Olist (Kaggle). The supplied project identifies CC BY-NC-SA 4.0; verify current licence terms before redistribution or commercial use.
