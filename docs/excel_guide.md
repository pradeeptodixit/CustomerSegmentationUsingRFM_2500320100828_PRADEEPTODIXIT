# Excel / Power Query Route

1. Excel → Data → Get Data → From Text/CSV; import the curated CSV exports or use the Excel workbook in reports.
2. In Power Query, set IDs and postal prefixes to Text; set timestamps to Date/Time; set quantities to Whole Number.
3. Use Trim/Clean on descriptive text only; do not normalize identifiers in a way that changes key values.
4. Review duplicates against the documented composite keys. Do not remove repeated review_id values without considering (review_id, order_id).
5. Replace conversion errors only after exporting/logging the affected records; preserve source files.
6. Load to worksheets or the Data Model. Build PivotTables for monthly revenue, state performance, category revenue, payment mix, review score and RFM segment.
7. Add slicers for purchase month, customer state, order status, category and RFM segment; connect slicers to relevant pivots.
8. Cross-check with `=SUM(Table[price_cents])/100`, `=COUNTA(Table[order_id])`, `=ROWS(UNIQUE(Table[customer_unique_id]))` (Excel 365), and compare with reports/kpis.json. Use COUNTIFS to validate status counts.
