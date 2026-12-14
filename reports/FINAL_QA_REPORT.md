# CUSTOMER360 — Final Submission QA Addendum

## Project-list alignment
The uploaded ABES project-list workbook identifies the selected topic as Project No. 2, **Customer Segmentation using RFM**, in Retail and E-commerce.

## Verification performed for this package
- The complete root-level Jupyter notebook contains 22 cells; every code cell is preceded by an explanatory Markdown cell.
- The notebook was executed in the package environment successfully.
- `python -m pytest -q`: **8 passed**.
- SQLite `PRAGMA integrity_check`: `ok`.
- SQLite `PRAGMA foreign_key_check`: zero rows.
- RFM population: 93,358 customer identities.
- Five non-empty segments: Champions, Loyal Customers, Recent Customers, Needs Attention and At Risk.
- Independent RFM recomputation: **20/20 sample customer rows matched** exported recency, frequency, monetary cents and segment labels.
- The Excel workbook contains five worksheets.
- Power BI source file and three-page PDF export are present.
- The consolidated PDF and presentation PDF were generated; the synopsis PDF is one page.
- Oracle compatibility templates are included but have not been executed against Oracle.
- The demo video is not included; only a recording script/checklist is provided.
- GitHub publication is not verified by this package build; the repository URL is included in the SRS and README.

## Important scope and evidence limitations
The Olist dataset does not provide complete refund/return, discount/promotion, cost/profit, campaign attribution, inventory or fraud-label data. The project does not claim to calculate those measures. The RFM labels are heuristic quintile-based groupings.

## Final status
The files and local analytical checks in this package have been verified. **External submission prerequisites remain:** populate and verify the GitHub repository; execute Oracle scripts if Oracle execution is required; demonstrate the PBIX drill-down interaction; and record/upload the requested demo video. Do not describe these external items as complete until evidence exists.
