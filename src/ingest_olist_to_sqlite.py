from pathlib import Path
import csv
import sqlite3

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "external" / "olist" / "archive"
PROCESSED = ROOT / "data" / "processed" / "olist"
DB = ROOT / "data" / "processed" / "customer360.db"

BATCH_SIZE = 5000

# Source CSV -> SQLite staging table
IMPORTS = [
    ("olist_customers_dataset.csv", "stg_customers"),
    ("olist_orders_dataset.csv", "stg_orders"),
    ("olist_order_items_dataset.csv", "stg_order_items"),
    ("olist_order_payments_dataset.csv", "stg_order_payments"),
    ("olist_order_reviews_dataset.csv", "stg_order_reviews"),
    ("olist_products_dataset.csv", "stg_products"),
    ("olist_sellers_dataset.csv", "stg_sellers"),
    ("product_category_name_translation.csv", "stg_product_categories"),
]

# Derived geolocation lookup -> SQLite staging table
DERIVED_IMPORTS = [
    (PROCESSED / "geolocation_zip_lookup.csv",
     "stg_geolocation_zip_lookup"),
]


def get_headers_and_validate(path, table, conn):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        headers = next(reader, None)

    if not headers:
        raise ValueError(f"Missing CSV header: {path}")

    if len(headers) != len(set(headers)):
        raise ValueError(f"Duplicate CSV headers: {path}")

    db_columns = [
        row[1]
        for row in conn.execute(f'PRAGMA table_info("{table}")')
    ]

    if not db_columns:
        raise ValueError(f"Target table does not exist: {table}")

    if headers != db_columns:
        raise ValueError(
            f"Header mismatch for {table}\n"
            f"CSV: {headers}\n"
            f"DB:  {db_columns}"
        )

    return headers


def import_csv(path, table, conn):
    headers = get_headers_and_validate(path, table, conn)

    placeholders = ",".join("?" for _ in headers)
    columns = ",".join(f'"{column}"' for column in headers)

    insert_sql = (
        f'INSERT INTO "{table}" ({columns}) '
        f'VALUES ({placeholders})'
    )

    inserted = 0
    batch = []

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        next(reader)

        for line_number, row in enumerate(reader, start=2):

            if len(row) != len(headers):
                raise ValueError(
                    f"Malformed row in {path.name}, "
                    f"line {line_number}: expected "
                    f"{len(headers)} fields, got {len(row)}"
                )

            # Preserve text; represent empty CSV fields as SQL NULL.
            values = tuple(value if value != "" else None for value in row)

            batch.append(values)

            if len(batch) >= BATCH_SIZE:
                conn.executemany(insert_sql, batch)
                inserted += len(batch)
                batch.clear()

        if batch:
            conn.executemany(insert_sql, batch)
            inserted += len(batch)

    return inserted


def main():
    print("=" * 75)
    print("CUSTOMER360 | CONTROLLED OLIST DATA INGESTION")
    print("=" * 75)

    if not DB.is_file():
        raise FileNotFoundError(f"Database not found: {DB}")

    all_imports = [
        (SOURCE / filename, table)
        for filename, table in IMPORTS
    ] + DERIVED_IMPORTS

    for path, table in all_imports:
        if not path.is_file():
            raise FileNotFoundError(f"Source file missing: {path}")

    conn = sqlite3.connect(DB, timeout=30)

    try:
        # Enable FK enforcement for this connection.
        conn.execute("PRAGMA foreign_keys = ON")

        # Preflight: verify all target tables exist and are empty.
        print("\nPRE-IMPORT VALIDATION")

        for path, table in all_imports:
            get_headers_and_validate(path, table, conn)

            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            if count != 0:
                raise RuntimeError(
                    f"Target table is not empty: {table} "
                    f"({count} rows). Import aborted."
                )

            print(f"[READY] {table} <- {path.name}")

        print("\nAll target tables are empty.")
        print("Starting one atomic SQLite transaction...")

        results = []
        total_rows = 0

        try:
            conn.execute("BEGIN IMMEDIATE")

            for path, table in all_imports:
                print(f"\nImporting {path.name} ...")

                inserted = import_csv(path, table, conn)

                actual = conn.execute(
                    f'SELECT COUNT(*) FROM "{table}"'
                ).fetchone()[0]

                if inserted != actual:
                    raise RuntimeError(
                        f"Row count mismatch for {table}: "
                        f"inserted={inserted}, database={actual}"
                    )

                results.append((table, inserted))
                total_rows += inserted

                print(f"[IMPORTED] {table}: {inserted:,} rows")

            integrity = conn.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if integrity != "ok":
                raise RuntimeError(
                    f"SQLite integrity check failed: {integrity}"
                )

            # Commit only after all imports and checks succeed.
            conn.commit()

        except Exception:
            conn.rollback()
            raise

        print("\n" + "=" * 75)
        print("INGESTION SUMMARY")
        print("=" * 75)

        for table, count in results:
            print(f"{table:<32} {count:>12,}")

        print("-" * 48)
        print(f"{'TOTAL ROWS':<32} {total_rows:>12,}")
        print("\nSQLite integrity:", integrity)
        print("Transaction: COMMITTED")
        print("Original CSV files: UNMODIFIED")
        print("\nINGESTION COMPLETED SUCCESSFULLY")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
