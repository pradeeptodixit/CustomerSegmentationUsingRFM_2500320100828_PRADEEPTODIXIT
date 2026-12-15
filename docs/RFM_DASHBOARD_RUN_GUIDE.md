# Standalone RFM Dashboard

A working interactive dashboard is provided in `app/rfm_dashboard.py`. It reads the committed customer-level RFM CSV export and does not require the SQLite database.

## Run

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install streamlit pandas
python -m streamlit run app/rfm_dashboard.py
```

## Interactions

- Segment multi-select filter.
- Minimum delivered-order filter.
- Minimum total RFM score filter.
- Customer count and delivered-order KPIs.
- Item-price revenue and average recency KPIs.
- Segment count, segment revenue and RFM-score charts.
- Customer-level detail table and filtered CSV download.

This Streamlit dashboard is a functional interactive alternative for review and demonstration. It is **not a Power BI `.pbix` file** and does not satisfy a strict requirement for a native Power BI report. The existing Power BI guide and DAX measures remain available for building the PBIX in Power BI Desktop.
