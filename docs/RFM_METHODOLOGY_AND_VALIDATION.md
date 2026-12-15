# RFM Methodology and Validation

## Population and grain
The model is at `customer_unique_id` grain. Only delivered orders are eligible. Frequency is the distinct count of delivered order IDs. Monetary is the sum of order-item prices; freight is excluded. The supplied customer-level export contains 93,358 identities and a Frequency sum of 96,478 delivered orders.

## Snapshot and recency
The source RFM run uses 2018-08-30 as its snapshot date. Recency is the whole-day difference between that snapshot and each customer's latest delivered purchase date. This is a historical dataset snapshot, not a current customer-state score.

## Tie-preserving scoring
For each metric, compute `rank(method='average', pct=True)`, multiply by five, take the ceiling, and clamp to 1–5. Reverse Recency (`6 - score`). Equal values receive equal scores. A concentrated metric such as Frequency can have fewer than five distinct score values; this avoids arbitrary splitting of ties.

```python
def score_metric(series, higher_is_better=True):
    percentile = series.rank(method="average", pct=True)
    scores = np.ceil(percentile * 5).clip(1, 5).astype(int)
    return scores if higher_is_better else (6 - scores)
```

## Segment rules
Applied in order: Champions (R>=4,F>=4,M>=4); At Risk (R<=2,F>=4); Loyal Customers (F>=4); Recent Customers (R>=4,F=3); Potential Loyalists (R=3,F=3); Hibernating (R<=2,F=3); Promising Customers is the fallback.

## Validation
93,358 customer identities; Frequency sum 96,478; all scores 1–5; identical values in each RFM metric map to one score; every customer has one segment; six segments are non-empty; segment item-price revenue totals R$13,221,498.11.

## Evidence boundary
The uploaded repository ZIP did not contain the SQLite database or nine raw Olist CSVs. The tie-preserving rescore was performed on the supplied customer-level RFM export. Transaction-level ETL, Oracle execution and an independent raw-order hand-check of 20 customers were not rerun. The 20-row CSV is a deterministic customer-level sample, not proof of a raw-source hand audit.

## Independent 20-customer source reconciliation

Run `python src/validate_rfm_sample.py` from the project root while the local SQLite database is present. The script recalculates frequency, last purchase, recency and item-price monetary value from the staging tables for the 20 sampled customer identities, writes `reports/rfm/manual_verification_20_results.csv`, and exits non-zero unless all 20 rows match. This verification must be executed on the machine containing the original local database before marking the hand-check requirement complete.
