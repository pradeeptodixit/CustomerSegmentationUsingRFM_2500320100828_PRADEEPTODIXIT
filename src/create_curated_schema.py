import sqlite3
from pathlib import Path

DB = Path("data/processed/customer360.db")

EXPECTED_STAGING_COUNTS = {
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


def main():
    if not DB.exists():
        raise FileNotFoundError(f"Database not found: {DB}")

    conn = sqlite3.connect(DB)

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        if conn.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
            raise RuntimeError("SQLite foreign-key enforcement is unavailable.")

        existing = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

        missing_staging = set(EXPECTED_STAGING_COUNTS) - existing
        if missing_staging:
            raise RuntimeError(
                f"Missing staging tables: {sorted(missing_staging)}"
            )

        existing_curated = set(CURATED_TABLES) & existing
        if existing_curated:
            raise RuntimeError(
                "Curated tables already exist. No changes made: "
                f"{sorted(existing_curated)}"
            )

        print("Checking staging row counts...")

        for table, expected in EXPECTED_STAGING_COUNTS.items():
            actual = conn.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

            if actual != expected:
                raise RuntimeError(
                    f"{table}: expected {expected:,}, found {actual:,}"
                )

            print(f"[PASS] {table}: {actual:,}")

        print("\nStarting curated schema transaction...")
        conn.execute("BEGIN IMMEDIATE")

        statements = [
            """
            CREATE TABLE dim_customers (
                customer_id TEXT PRIMARY KEY,
                customer_unique_id TEXT NOT NULL,
                customer_zip_code_prefix TEXT NOT NULL,
                customer_city TEXT NOT NULL,
                customer_state TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE dim_products (
                product_id TEXT PRIMARY KEY,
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
                seller_id TEXT PRIMARY KEY,
                seller_zip_code_prefix TEXT NOT NULL,
                seller_city TEXT NOT NULL,
                seller_state TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE dim_geolocation (
                geolocation_zip_code_prefix TEXT PRIMARY KEY,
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
            CREATE TABLE dim_date (
                date_key INTEGER PRIMARY KEY,
                full_date TEXT NOT NULL UNIQUE,
                year INTEGER NOT NULL,
                quarter INTEGER NOT NULL,
                month INTEGER NOT NULL,
                month_name TEXT NOT NULL,
                day INTEGER NOT NULL,
                weekday INTEGER NOT NULL,
                day_name TEXT NOT NULL,
                is_weekend INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
            )
            """,
            """
            CREATE TABLE fact_orders (
                order_id TEXT PRIMARY KEY,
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
            """
            CREATE TABLE fact_order_items (
                order_id TEXT NOT NULL,
                order_item_id INTEGER NOT NULL,
                product_id TEXT NOT NULL,
                seller_id TEXT NOT NULL,
                shipping_limit_date TEXT NOT NULL,
                shipping_limit_date_key INTEGER NOT NULL,
                price_cents INTEGER NOT NULL,
                freight_value_cents INTEGER NOT NULL,

                PRIMARY KEY (order_id, order_item_id),

                FOREIGN KEY (order_id)
                    REFERENCES fact_orders(order_id),
                FOREIGN KEY (product_id)
                    REFERENCES dim_products(product_id),
                FOREIGN KEY (seller_id)
                    REFERENCES dim_sellers(seller_id),
                FOREIGN KEY (shipping_limit_date_key)
                    REFERENCES dim_date(date_key)
            )
            """,
            """
            CREATE TABLE fact_payments (
                order_id TEXT NOT NULL,
                payment_sequential INTEGER NOT NULL,
                payment_type TEXT NOT NULL,
                payment_installments INTEGER NOT NULL,
                payment_value_cents INTEGER NOT NULL,

                PRIMARY KEY (order_id, payment_sequential),

                FOREIGN KEY (order_id)
                    REFERENCES fact_orders(order_id)
            )
            """,
            """
            CREATE TABLE fact_reviews (
                review_id TEXT NOT NULL,
                order_id TEXT NOT NULL,
                review_score INTEGER NOT NULL,
                review_comment_title TEXT,
                review_comment_message TEXT,
                review_creation_date TEXT NOT NULL,
                review_answer_timestamp TEXT NOT NULL,
                review_creation_date_key INTEGER NOT NULL,
                review_answer_date_key INTEGER NOT NULL,

                PRIMARY KEY (review_id, order_id),

                FOREIGN KEY (order_id)
                    REFERENCES fact_orders(order_id),
                FOREIGN KEY (review_creation_date_key)
                    REFERENCES dim_date(date_key),
                FOREIGN KEY (review_answer_date_key)
                    REFERENCES dim_date(date_key)
            )
            """,
            """
            CREATE TABLE data_quality_issues (
                issue_id INTEGER PRIMARY KEY,
                source_table TEXT NOT NULL,
                record_key TEXT NOT NULL,
                rule_code TEXT NOT NULL,
                severity TEXT NOT NULL,
                observed_value TEXT,
                issue_description TEXT NOT NULL
            )
            """,
        ]

        for statement in statements:
            conn.execute(statement)

        print("\nCreated curated tables:")
        for table in CURATED_TABLES:
            print(f"[CREATED] {table}")

        actual_tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

        if not set(CURATED_TABLES).issubset(actual_tables):
            raise RuntimeError("Curated table verification failed.")

        if not set(EXPECTED_STAGING_COUNTS).issubset(actual_tables):
            raise RuntimeError("A staging table is missing.")

        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"SQLite integrity check failed: {integrity}")

        conn.commit()

        print("\nSQLite integrity:", integrity)
        print("Curated tables created:", len(CURATED_TABLES))
        print("Staging tables preserved:", len(EXPECTED_STAGING_COUNTS))
        print("Transaction: COMMITTED")
        print("Curated schema creation completed successfully.")

    except Exception:
        if conn.in_transaction:
            conn.rollback()
        print("\nTransaction: ROLLED BACK")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()
