"""Independently reconcile the 20-row RFM sample to the local staging database."""
import csv
import sqlite3
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

DB = Path("data/processed/customer360.db")
SAMPLE = Path("reports/rfm/verification_sample_20.csv")
OUTPUT = Path("reports/rfm/manual_verification_20_results.csv")


def to_cents(value):
    cents = Decimal(str(value).strip()) * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"Invalid precision in source monetary value: {value}")
    return int(cents)


def main():
    if not DB.exists():
        raise FileNotFoundError(f"Local database not found: {DB}")
    with SAMPLE.open(newline="", encoding="utf-8-sig") as f:
        sample = list(csv.DictReader(f))
    if len(sample) != 20:
        raise ValueError(f"Expected exactly 20 sample customers; found {len(sample)}")
    ids = [row["customer_unique_id"] for row in sample]
    if len(set(ids)) != 20:
        raise ValueError("Sample customer IDs are not unique")

    placeholders = ",".join("?" for _ in ids)
    with sqlite3.connect(DB) as conn:
        latest = conn.execute("""
            SELECT MAX(o.order_purchase_timestamp)
            FROM stg_orders o
            WHERE LOWER(TRIM(o.order_status))='delivered'
        """).fetchone()[0]
        if not latest:
            raise RuntimeError("No delivered order timestamps found")
        snapshot = datetime.fromisoformat(latest).date() + timedelta(days=1)
        rows = conn.execute(f"""
            SELECT c.customer_unique_id,
                   COUNT(DISTINCT o.order_id) AS frequency,
                   MAX(o.order_purchase_timestamp) AS last_purchase,
                   SUM(CAST(ROUND(CAST(i.price AS NUMERIC)*100,0) AS INTEGER)) AS monetary_cents
            FROM stg_customers c
            JOIN stg_orders o ON o.customer_id=c.customer_id
            JOIN stg_order_items i ON i.order_id=o.order_id
            WHERE LOWER(TRIM(o.order_status))='delivered'
              AND c.customer_unique_id IN ({placeholders})
            GROUP BY c.customer_unique_id
        """, ids).fetchall()

    actual = {r[0]: r for r in rows}
    results=[]
    for expected in sample:
        cid=expected["customer_unique_id"]
        if cid not in actual:
            results.append({"customer_unique_id":cid,"Status":"FAIL","Reason":"No delivered source rows"})
            continue
        _, freq, last_purchase, monetary_cents = actual[cid]
        last_dt=datetime.fromisoformat(last_purchase)
        recency=(snapshot-last_dt.date()).days
        expected_money=to_cents(expected["Monetary"])
        checks={
            "Frequency_Match": int(expected["Frequency"])==int(freq),
            "Last_Purchase_Match": expected["Last_Purchase"]==last_purchase,
            "Recency_Match": int(expected["Recency_Days"])==recency,
            "Monetary_Match": expected_money==int(monetary_cents or 0),
        }
        results.append({
            "customer_unique_id":cid,
            "Expected_Frequency":int(expected["Frequency"]),"Source_Frequency":int(freq),
            "Expected_Last_Purchase":expected["Last_Purchase"],"Source_Last_Purchase":last_purchase,
            "Expected_Recency_Days":int(expected["Recency_Days"]),"Source_Recency_Days":recency,
            "Expected_Monetary":expected["Monetary"],
            "Source_Monetary":f"{Decimal(int(monetary_cents or 0))/100:.2f}",
            **checks,"Status":"PASS" if all(checks.values()) else "FAIL",
        })

    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    with OUTPUT.open("w",newline="",encoding="utf-8") as f:
        fields=list(dict.fromkeys(k for row in results for k in row))
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader(); writer.writerows(results)
    passed=sum(r["Status"]=="PASS" for r in results)
    print(f"Snapshot date: {snapshot}")
    print(f"20-customer source reconciliation: {passed}/20 passed")
    print(f"Results: {OUTPUT.resolve()}")
    if passed != 20:
        raise SystemExit("Manual sample reconciliation FAILED. Review the result CSV before submission.")
    print("PASS: all 20 sample customers match independent source calculations.")

if __name__=="__main__":
    main()
