from pathlib import Path
import sqlite3
from datetime import datetime, timezone

DB_PATH = Path("data/processed/customer360.db")

# --------------------------------------------------
# SAFETY CHECK
# --------------------------------------------------

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

if DB_PATH.exists():
    raise FileExistsError(
        f"Database already exists: {DB_PATH.resolve()}\n"
        "No existing database was modified. "
        "Inspect it before deciding what to do next."
    )

# --------------------------------------------------
# STAGING SCHEMA
# All source columns are TEXT to preserve source values.
# No primary keys or foreign keys at this stage.
# --------------------------------------------------

TABLES = {
    "stg_customers": [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state"
    ],

    "stg_orders": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ],

    "stg_order_items": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value"
    ],

    "stg_order_payments": [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value"
    ],

    "stg_order_reviews": [
        "review_id",
        "order_id",
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp"
    ],

    "stg_products": [
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ],

    "stg_sellers": [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state"
    ],

    "stg_product_categories": [
        "product_category_name",
        "product_category_name_english"
    ],

    "stg_geolocation_zip_lookup": [
        "geolocation_zip_code_prefix",
        "primary_city",
        "primary_state",
        "latitude_median",
        "longitude_median",
        "record_count",
        "valid_coordinate_count",
        "anomaly_count",
        "distinct_city_count",
        "distinct_state_count"
    ]
}

print("=" * 80)
print("CUSTOMER360 | SQLITE DATABASE INITIALIZATION")
print("=" * 80)

connection = None
created = False

try:
    # Create a new database without opening or replacing an
    # existing database.
    connection = sqlite3.connect(DB_PATH)
    created = True

    connection.execute("PRAGMA foreign_keys = ON")

    with connection:
        connection.execute("""
            CREATE TABLE schema_metadata (
                schema_version INTEGER NOT NULL,
                database_name TEXT NOT NULL,
                created_utc TEXT NOT NULL,
                description TEXT NOT NULL
            )
        """)

        for table_name, columns in TABLES.items():

            column_definitions = ",\n".join(
                f'"{column}" TEXT'
                for column in columns
            )

            sql = f"""
                CREATE TABLE "{table_name}" (
                    {column_definitions}
                )
            """

            connection.execute(sql)

        connection.execute(
            """
            INSERT INTO schema_metadata (
                schema_version,
                database_name,
                created_utc,
                description
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                1,
                "CUSTOMER360",
                datetime.now(timezone.utc).isoformat(),
                "Initial source-preserving SQLite staging schema"
            )
        )

        connection.execute("PRAGMA user_version = 1")

    # --------------------------------------------------
    # VERIFY DATABASE
    # --------------------------------------------------

    print("\nDATABASE CREATED")
    print("Location:", DB_PATH.resolve())

    print("\nSTAGING TABLE VERIFICATION")

    actual_tables = {
        row[0]
        for row in connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """)
    }

    expected_tables = set(TABLES) | {"schema_metadata"}

    assert actual_tables == expected_tables, (
        f"Table mismatch. Expected {expected_tables}, "
        f"found {actual_tables}"
    )

    for table_name, expected_columns in TABLES.items():

        actual_columns = [
            row[1]
            for row in connection.execute(
                f'PRAGMA table_info("{table_name}")'
            )
        ]

        assert actual_columns == expected_columns

        print(
            f"{table_name:<32} "
            f"{len(actual_columns):>2} columns"
        )

    metadata = connection.execute("""
        SELECT schema_version, database_name, created_utc
        FROM schema_metadata
    """).fetchone()

    print("\nSCHEMA METADATA")
    print("Version:", metadata[0])
    print("Database:", metadata[1])
    print("Created UTC:", metadata[2])

    integrity = connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    print("\nINTEGRITY CHECK:", integrity)

    assert integrity == "ok"

    print("\nTotal staging tables:", len(TABLES))
    print("Metadata tables: 1")
    print("Total tables:", len(actual_tables))

    print("\n" + "=" * 80)
    print("DATABASE INITIALIZATION SUCCESSFUL")
    print("=" * 80)

except Exception:
    if connection is not None:
        connection.close()
        connection = None

    # Remove only the newly created database if initialization
    # failed. Never remove a database that existed beforehand.
    if created and DB_PATH.exists():
        DB_PATH.unlink()

    raise

finally:
    if connection is not None:
        connection.close()
