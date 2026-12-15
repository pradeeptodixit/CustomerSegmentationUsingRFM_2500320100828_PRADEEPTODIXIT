import hashlib
import sqlite3
from pathlib import Path

DB = Path("data/processed/customer360.db")
BACKUP = Path("data/processed/customer360_pre_pk_correction_20261212.db")

STAGING_COUNTS = {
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

CURATED_TABLES = [
    "dim_customers",
    "dim_products",
    "dim_sellers",
    "dim_geolocation",
    "dim_date",
    "fact_orders",
    "fact_order_items",
    "fact_payments",
    "fact_reviews",
    "data_quality_issues",
]

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if not DB.exists() or not BACKUP.exists():
        raise FileNotFoundError("Original database or verified backup is missing.")

    original_hash = sha256(DB)
    backup_hash = sha256(BACKUP)

    if original_hash != backup_hash:
        raise RuntimeError("Backup hash mismatch. Migration cancelled.")

    print("[PASS] Original and backup SHA-256 hashes match.")

    conn = sqlite3.connect(DB)

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        for table, expected in STAGING_COUNTS.items():
            actual = conn.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            if actual != expected:
                raise RuntimeError(
                    f"{table}: expected {expected}, found {actual}"
                )

            print(f"[PASS] {table}: {actual:,}")

        for table in CURATED_TABLES:
            count = conn.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            if count != 0:
                raise RuntimeError(
                    f"{table} is not empty. Migration cancelled."
                )

        print("[PASS] All ten curated tables are empty.")

        protected = [
            "dim_customers",
            "dim_products",
            "dim_sellers",
            "dim_geolocation",
            "fact_orders",
        ]

        for table in protected:
            objects = conn.execute(
                """
                SELECT type, name
                FROM sqlite_master
                WHERE tbl_name = ?
                  AND type IN ('index', 'trigger')
                  AND name NOT LIKE 'sqlite_autoindex_%'
                """,
                (table,)
            ).fetchall()

            if objects:
                raise RuntimeError(
                    f"Unexpected custom indexes/triggers on {table}: {objects}"
                )

        conn.execute("PRAGMA foreign_keys = OFF")

        if conn.execute("PRAGMA foreign_keys").fetchone()[0] != 0:
            raise RuntimeError("Could not disable foreign keys safely.")

        conn.execute("BEGIN IMMEDIATE")

        # Drop only the five affected, empty tables.
        for table in [
            "fact_orders",
            "dim_customers",
            "dim_products",
            "dim_sellers",
            "dim_geolocation",
        ]:
            conn.execute(f'DROP TABLE "{table}"')

        statements = [
            """
            CREATE TABLE dim_customers (
                customer_id TEXT PRIMARY KEY NOT NULL,
                customer_unique_id TEXT NOT NULL,
                customer_zip_code_prefix TEXT NOT NULL,
                customer_city TEXT NOT NULL,
                customer_state TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE dim_products (
                product_id TEXT PRIMARY KEY NOT NULL,
                product_category_name TEXT,
                product_category_name_english TEXT,
                product_name_length INTEGER,
                product_description_length INTEGER,
                product_photos_qty INTEGER,
                product_weight_g INTEGER,
                product_length_cm INTEGER,
                product_height_cm INTEGER,
                product_width_cm INTEGER
            )
            """,
            """
            CREATE TABLE dim_sellers (
                seller_id TEXT PRIMARY KEY NOT NULL,
                seller_zip_code_prefix TEXT NOT NULL,
                seller_city TEXT NOT NULL,
                seller_state TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE dim_geolocation (
                geolocation_zip_code_prefix TEXT PRIMARY KEY NOT NULL,
                primary_city TEXT,
                primary_state TEXT,
                latitude_median REAL,
                longitude_median REAL,
                record_count INTEGER NOT NULL,
                valid_coordinate_count INTEGER NOT NULL,
                anomaly_count INTEGER NOT NULL,
                distinct_city_count INTEGER NOT NULL,
                distinct_state_count INTEGER NOT NULL
            )
            """,
            """
            CREATE TABLE fact_orders (
                order_id TEXT PRIMARY KEY NOT NULL,
                customer_id TEXT NOT NULL,
                order_status TEXT NOT NULL,
                order_purchase_timestamp TEXT NOT NULL,
                order_approved_at TEXT,
                order_delivered_carrier_date TEXT,
                order_delivered_customer_date TEXT,
                order_estimated_delivery_date TEXT NOT NULL,
                purchase_date_key INTEGER NOT NULL,
                approval_date_key INTEGER,
                carrier_date_key INTEGER,
                delivery_date_key INTEGER,
                estimated_delivery_date_key INTEGER NOT NULL,

                FOREIGN KEY (customer_id)
                    REFERENCES dim_customers(customer_id),
                FOREIGN KEY (purchase_date_key)
                    REFERENCES dim_date(date_key),
                FOREIGN KEY (approval_date_key)
                    REFERENCES dim_date(date_key),
                FOREIGN KEY (carrier_date_key)
                    REFERENCES dim_date(date_key),
                FOREIGN KEY (delivery_date_key)
                    REFERENCES dim_date(date_key),
                FOREIGN KEY (estimated_delivery_date_key)
                    REFERENCES dim_date(date_key)
            )
            """,
        ]

        for statement in statements:
            conn.execute(statement)

        # Confirm the five corrected primary keys are explicitly NOT NULL.
        primary_keys = {
            "dim_customers": "customer_id",
            "dim_products": "product_id",
            "dim_sellers": "seller_id",
            "dim_geolocation": "geolocation_zip_code_prefix",
            "fact_orders": "order_id",
        }

        for table, column in primary_keys.items():
            info = conn.execute(
                f'PRAGMA table_info("{table}")'
            ).fetchall()

            match = next(row for row in info if row[1] == column)

            if match[3] != 1 or match[5] != 1:
                raise RuntimeError(
                    f"Primary-key constraint verification failed: {table}.{column}"
                )

            print(f"[PASS] {table}.{column}: PRIMARY KEY NOT NULL")

        violations = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            raise RuntimeError(
                f"Foreign-key violations detected: {violations[:10]}"
            )

        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        if integrity != "ok":
            raise RuntimeError(f"SQLite integrity failure: {integrity}")

        conn.commit()

        conn.execute("PRAGMA foreign_keys = ON")

        if conn.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
            raise RuntimeError("Foreign-key enforcement could not be restored.")

        print("\nSQLite integrity:", integrity)
        print("Foreign-key check: passed")
        print("Transaction: COMMITTED")
        print("Corrective migration completed successfully.")

    except Exception:
        if conn.in_transaction:
            conn.rollback()

        print("\nMIGRATION FAILED — transaction rolled back.")
        raise

    finally:
        if conn.in_transaction:
            conn.rollback()

        conn.execute("PRAGMA foreign_keys = ON")
        conn.close()


if __name__ == "__main__":
    main()
