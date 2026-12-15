from pathlib import Path
import sqlite3

DB = Path("data/processed/customer360.db")

TABLES = [
    "stg_customers",
    "stg_orders",
    "stg_order_items",
    "stg_order_payments",
    "stg_order_reviews",
    "stg_products",
    "stg_sellers",
    "stg_product_categories",
    "stg_geolocation_zip_lookup",
]

EXPECTED = {
    "stg_customers": 99441,
    "stg_orders": 99441,
    "stg_order_items": 112650,
    "stg_order_payments": 103886,
    "stg_order_reviews": 99224,
    "stg_products": 32951,
    "stg_sellers": 3095,
    "stg_product_categories": 71,
    "stg_geolocation_zip_lookup": 19015,
}

print("=" * 75)
print("CUSTOMER360 | POST-INGESTION DATABASE AUDIT")
print("=" * 75)

if not DB.is_file():
    raise FileNotFoundError(f"Database not found: {DB}")

total = 0
all_passed = True

with sqlite3.connect(DB) as conn:

    print("\nTABLE-WISE ROW COUNT VERIFICATION\n")

    for table in TABLES:
        actual = conn.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        ).fetchone()[0]

        expected = EXPECTED[table]
        passed = actual == expected

        total += actual
        all_passed = all_passed and passed

        status = "PASS" if passed else "FAIL"

        print(
            f"[{status}] {table:<32} "
            f"Actual: {actual:>10,} | "
            f"Expected: {expected:>10,}"
        )

    print("\n" + "-" * 75)
    print(f"TOTAL DATABASE RECORDS: {total:,}")
    print("EXPECTED TOTAL:         569,774")

    total_passed = total == 569774
    all_passed = all_passed and total_passed

    print("\nDATABASE INTEGRITY CHECK")

    integrity = conn.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    print("Integrity:", integrity)

    if integrity != "ok":
        all_passed = False

    print("\nDATABASE TABLE COUNT")

    table_count = conn.execute("""
        SELECT COUNT(*)
        FROM sqlite_master
        WHERE type = 'table'
    """).fetchone()[0]

    print("Total tables:", table_count)

print("\n" + "=" * 75)
print("AUDIT RESULT:", "ALL CHECKS PASSED" if all_passed else "CHECKS FAILED")
print("=" * 75)
