# CUSTOMER360 — Intelligent Customer Segmentation & Revenue Intelligence

**Selected project:** Project No. 2 — Customer Segmentation using RFM (Retail and e-commerce)
**Project owner:** Pradeepto Dixit
**GitHub repository:** https://github.com/pradeeptodixit/CustomerSegmentationUsingRFM_2500320100828_PRADEEPTODIXIT

## Project overview
CUSTOMER360 integrates the Brazilian E-Commerce Public Dataset by Olist into a source-preserving SQLite staging layer and a typed curated analytical model. Python and SQL are used for data engineering and RFM/customer analytics. Excel, Power BI and Streamlit provide reporting routes.

## Main deliverables
- `CUSTOMER360_Analysis.ipynb` — complete analytical notebook with explanatory Markdown, RFM calculation, visualizations, manual 20-customer validation and final insights.
- `docs/CUSTOMER360_SRS.docx` / `docs/CUSTOMER360_SRS.pdf` — separate Software Requirements Specification.
- `docs/CUSTOMER360_Project_Synopsis.docx` / PDF — project synopsis.
- `presentation/CUSTOMER360_HCL_Presentation.pptx` / PDF — presentation.
- `data/processed/customer360.db` — SQLite staging and curated database.
- `reports/CUSTOMER360_Analytics.xlsx` — five-sheet analytical workbook.
- `reports/CUSTOMER360_PowerBI_Report.pbix` and PDF export — three-page Power BI report.
- `oracle/` — Oracle-compatible DDL, loading outline, views and query templates. These are not Oracle-tested.
- `reports/rfm_manual_check_20_customers.csv` — independent sample validation.
- `submission/ACCEPTANCE_TRACEABILITY.csv` — project-list compliance status.

## Dataset
Brazilian E-Commerce Public Dataset by Olist (Kaggle), nine CSV files. The supplied project identifies the licence as CC BY-NC-SA 4.0. Attribution, non-commercial and ShareAlike conditions apply. Verify the current source-page licence before redistribution or commercial use.

## Verified project facts
- 569,774 source/staging rows across nine inputs.
- 99,441 orders; 112,650 order items; 96,096 customer identities in the customer dimension.
- 93,358 customer identities included in the delivered-order RFM population.
- Five non-empty RFM segments; 20-customer independent recomputation sample included.
- Item-price revenue: R$13,591,643.70; freight and payment totals are separate.
- Data-quality register: 444 exceptions.
- SQLite integrity check: `ok`; foreign-key check: zero violations.
- Supplied automated test report: 8 tests passed.

## Local run (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
jupyter notebook CUSTOMER360_Analysis.ipynb
streamlit run app\streamlit_app.py
```
The supplied database is already populated. Do not rerun the curated population script against a non-empty curated layer.

## Scope limitations
The Olist source does not contain complete returns/refunds, discount/promotions, costs, profit, marketing campaign attribution, inventory or fraud labels. These analyses are not claimed. Item-price revenue is not profit or net revenue. RFM labels are heuristic quintile-based segments.

## Important completion notes
- Oracle scripts in `oracle/` are templates; Oracle execution is not claimed.
- The Power BI PDF export is included; demonstrate the report interactions in the PBIX during evaluation.
- The project-list requires a demo video; a recording script is included in `submission/DEMO_VIDEO_SCRIPT.md`, but a video recording must still be made.
- GitHub publication must be verified after the repository is populated.
