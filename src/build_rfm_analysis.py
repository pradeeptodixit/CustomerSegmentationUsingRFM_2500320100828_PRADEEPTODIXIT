import csv
import sqlite3
from collections import defaultdict
from datetime import datetime, date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd
import numpy as np

DB_PATH = Path("data/processed/customer360.db")
OUTPUT_DIR = Path("reports/rfm")

def money_to_cents(value):
    """Convert source monetary text to integer cents without binary floats."""
    amount = Decimal(str(value).strip())
    cents = amount * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"Monetary value has more than two decimals: {value}")
    return int(cents)

def score_metric(series, higher_is_better=True):
    """Assign 1–5 percentile scores; equal metric values always share a score."""
    percentile = series.rank(method="average", pct=True)
    scores = np.ceil(percentile * 5).clip(1, 5).astype(int)
    return scores if higher_is_better else (6 - scores)

def assign_segment(row):
    """Assign one segment using tie-preserving RFM scores."""
    r, f, m = int(row["R_Score"]), int(row["F_Score"]), int(row["M_Score"])
    if r >= 4 and f >= 4 and m >= 4: return "Champions"
    if r <= 2 and f >= 4: return "At Risk"
    if f >= 4: return "Loyal Customers"
    if r >= 4 and f == 3: return "Recent Customers"
    if r == 3 and f == 3: return "Potential Loyalists"
    if r <= 2 and f == 3: return "Hibernating"
    return "Promising Customers"

def main():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        orders = pd.read_sql_query("""
            SELECT
                o.order_id,
                c.customer_unique_id,
                o.order_purchase_timestamp
            FROM stg_orders AS o
            INNER JOIN stg_customers AS c
                ON o.customer_id = c.customer_id
            WHERE LOWER(TRIM(o.order_status)) = 'delivered'
              AND TRIM(COALESCE(c.customer_unique_id, '')) <> ''
              AND TRIM(COALESCE(o.order_purchase_timestamp, '')) <> ''
            ORDER BY c.customer_unique_id, o.order_id
        """, conn)

        item_rows = conn.execute("""
            SELECT i.order_id, i.price
            FROM stg_order_items AS i
            INNER JOIN stg_orders AS o
                ON i.order_id = o.order_id
            WHERE LOWER(TRIM(o.order_status)) = 'delivered'
        """).fetchall()

    if orders.empty:
        raise RuntimeError("No eligible delivered orders were found.")

    # Aggregate item price at order level using integer cents.
    order_item_cents = defaultdict(int)
    for order_id, price in item_rows:
        order_item_cents[order_id] += money_to_cents(price)

    orders["purchase_dt"] = pd.to_datetime(
        orders["order_purchase_timestamp"], errors="coerce"
    )
    orders = orders.dropna(subset=["purchase_dt"])

    # Exclude any delivered order whose item value cannot be established.
    orders = orders[orders["order_id"].isin(order_item_cents)].copy()
    if orders.empty:
        raise RuntimeError("No delivered orders have valid item-price records.")

    orders["item_value_cents"] = orders["order_id"].map(order_item_cents)

    # Snapshot is one calendar day after the latest eligible purchase date.
    snapshot_date = (
        orders["purchase_dt"].max().date() + timedelta(days=1)
    )

    customer_rfm = (
        orders.groupby("customer_unique_id", as_index=False)
        .agg(
            Last_Purchase=("purchase_dt", "max"),
            Frequency=("order_id", "nunique"),
            Monetary_Cents=("item_value_cents", "sum"),
        )
    )

    customer_rfm["Recency_Days"] = customer_rfm["Last_Purchase"].apply(
        lambda value: (snapshot_date - value.date()).days
    )

    # Stable ordering makes tie resolution reproducible.
    customer_rfm = customer_rfm.sort_values(
        "customer_unique_id", kind="mergesort"
    ).reset_index(drop=True)

    customer_rfm["R_Score"] = score_metric(
        customer_rfm["Recency_Days"], higher_is_better=False
    )
    customer_rfm["F_Score"] = score_metric(
        customer_rfm["Frequency"], higher_is_better=True
    )
    customer_rfm["M_Score"] = score_metric(
        customer_rfm["Monetary_Cents"], higher_is_better=True
    )

    customer_rfm["RFM_Score"] = (
        customer_rfm["R_Score"].astype(str)
        + customer_rfm["F_Score"].astype(str)
        + customer_rfm["M_Score"].astype(str)
    )
    customer_rfm["RFM_Total"] = (
        customer_rfm["R_Score"]
        + customer_rfm["F_Score"]
        + customer_rfm["M_Score"]
    )
    customer_rfm["Segment"] = customer_rfm.apply(assign_segment, axis=1)
    customer_rfm["Monetary"] = customer_rfm["Monetary_Cents"].map(
        lambda cents: f"{Decimal(int(cents)) / Decimal(100):.2f}"
    )
    customer_rfm["Last_Purchase"] = customer_rfm["Last_Purchase"].dt.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # Final customer-level output.
    customer_columns = [
        "customer_unique_id", "Last_Purchase", "Recency_Days",
        "Frequency", "Monetary", "R_Score", "F_Score",
        "M_Score", "RFM_Score", "RFM_Total", "Segment"
    ]
    customer_output = customer_rfm[customer_columns]
    customer_output.to_csv(
        OUTPUT_DIR / "customer_rfm.csv", index=False, quoting=csv.QUOTE_MINIMAL
    )

    # Segment-level customer count and item revenue.
    summary = (
        customer_rfm.groupby("Segment", as_index=False)
        .agg(
            Customer_Count=("customer_unique_id", "count"),
            Item_Revenue_Cents=("Monetary_Cents", "sum"),
            Average_Frequency=("Frequency", "mean"),
            Average_Recency_Days=("Recency_Days", "mean"),
        )
        .sort_values("Customer_Count", ascending=False)
    )
    summary["Item_Revenue"] = summary["Item_Revenue_Cents"].map(
        lambda cents: f"{Decimal(int(cents)) / Decimal(100):.2f}"
    )
    summary = summary[
        ["Segment", "Customer_Count", "Item_Revenue",
         "Average_Frequency", "Average_Recency_Days"]
    ]
    summary.to_csv(OUTPUT_DIR / "segment_summary.csv", index=False)

    # Stable 20-customer sample for manual checking against source orders/items.
    sample = customer_rfm.head(20)[customer_columns]
    sample.to_csv(OUTPUT_DIR / "verification_sample_20.csv", index=False)

    # Data-quality and acceptance checks.
    segment_count = customer_rfm["Segment"].nunique()
    one_order_customers = int((customer_rfm["Frequency"] == 1).sum())
    repeat_customers = int((customer_rfm["Frequency"] > 1).sum())
    tie_recency = int(customer_rfm["Recency_Days"].duplicated(keep=False).sum())
    tie_frequency = int(customer_rfm["Frequency"].duplicated(keep=False).sum())
    tie_monetary = int(customer_rfm["Monetary_Cents"].duplicated(keep=False).sum())

    assert customer_rfm["Segment"].notna().all()
    assert customer_rfm["R_Score"].between(1, 5).all()
    assert customer_rfm["F_Score"].between(1, 5).all()
    assert customer_rfm["M_Score"].between(1, 5).all()
    assert customer_rfm["Frequency"].ge(1).all()
    assert len(sample) == min(20, len(customer_rfm))
    assert segment_count >= 4, f"Only {segment_count} segments were produced."

    report_lines = [
        "CUSTOMER360 — RFM ANALYSIS RUN REPORT",
        "=" * 48,
        f"Database: {DB_PATH}",
        f"Snapshot date: {snapshot_date.isoformat()}",
        "Eligible order status: delivered",
        "Customer identity key: customer_unique_id",
        "Frequency: distinct delivered orders",
        "Monetary: sum of item prices; freight excluded",
        "Tie handling: average percentile rank; identical metric values share scores",
        "",
        f"Eligible delivered orders: {orders['order_id'].nunique():,}",
        f"Customers analysed: {len(customer_rfm):,}",
        f"One-order customers: {one_order_customers:,}",
        f"Repeat customers: {repeat_customers:,}",
        f"Segments produced: {segment_count}",
        f"Customers in sample file: {len(sample)}",
        "",
        f"Customers involved in Recency ties: {tie_recency:,}",
        f"Customers involved in Frequency ties: {tie_frequency:,}",
        f"Customers involved in Monetary ties: {tie_monetary:,}",
        "",
        "REFUND LIMITATION",
        "The available Olist source tables do not provide a dedicated",
        "refund transaction field/table in this analysis input. Cancelled",
        "orders are not treated as refunds and no refund values are invented.",
        "Refund handling therefore remains a documented limitation/test case.",
        "",
        "CHECKS",
        "All customers have non-null RFM scores and a segment.",
        "All three RFM scores are within 1–5.",
        f"Acceptance check (at least four segments): PASS ({segment_count})",
        "Database access was read-only; no source tables were modified.",
        "",
        "OUTPUT FILES",
        "customer_rfm.csv",
        "segment_summary.csv",
        "verification_sample_20.csv",
        "rfm_run_report.txt",
    ]

    (OUTPUT_DIR / "rfm_run_report.txt").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )

    print("\n".join(report_lines))
    print("\nSegment summary:")
    print(summary.to_string(index=False))
    print(f"\nOutput directory: {OUTPUT_DIR.resolve()}")

if __name__ == "__main__":
    main()
