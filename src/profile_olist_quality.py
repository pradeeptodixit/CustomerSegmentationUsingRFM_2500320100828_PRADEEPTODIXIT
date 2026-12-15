from pathlib import Path
import pandas as pd

DATA_DIR = Path("data/external/olist/archive")
CHUNK_SIZE = 100_000

KEYS = {
    "olist_customers_dataset.csv": ["customer_id"],
    "olist_orders_dataset.csv": ["order_id"],
    "olist_products_dataset.csv": ["product_id"],
    "olist_sellers_dataset.csv": ["seller_id"],
    "olist_order_reviews_dataset.csv": ["review_id"],
    "olist_order_items_dataset.csv": ["order_id", "order_item_id"],
    "olist_order_payments_dataset.csv": ["order_id", "payment_sequential"],
    "product_category_name_translation.csv": ["product_category_name"],
}

print("=" * 90)
print("CUSTOMER360 | DATA QUALITY AND KEY PROFILING")
print("=" * 90)

for filename in sorted(p.name for p in DATA_DIR.glob("*.csv")):
    path = DATA_DIR / filename

    print("\n" + "-" * 90)
    print(f"FILE: {filename}")

    missing_counts = {}
    seen_keys = set()
    duplicate_count = 0
    null_key_count = 0
    total_rows = 0

    key_columns = KEYS.get(filename, [])

    for chunk in pd.read_csv(
        path,
        dtype="string",
        chunksize=CHUNK_SIZE,
        encoding="utf-8-sig"
    ):
        total_rows += len(chunk)

        for column, count in chunk.isna().sum().items():
            missing_counts[column] = (
                missing_counts.get(column, 0) + int(count)
            )

        if key_columns:
            for values in zip(*(chunk[col].tolist() for col in key_columns)):
                if any(pd.isna(value) for value in values):
                    null_key_count += 1
                    continue

                if values in seen_keys:
                    duplicate_count += 1
                else:
                    seen_keys.add(values)

    print(f"TOTAL ROWS: {total_rows:,}")

    print("MISSING VALUES:")
    nonzero_missing = {
        column: count
        for column, count in missing_counts.items()
        if count > 0
    }

    if nonzero_missing:
        for column, count in nonzero_missing.items():
            print(f"  {column}: {count:,}")
    else:
        print("  None detected")

    if key_columns:
        print(f"CANDIDATE KEY: {key_columns}")
        print(f"NULL KEY ROWS: {null_key_count:,}")
        print(f"DUPLICATE KEY ROWS: {duplicate_count:,}")
    else:
        print("CANDIDATE KEY: Not evaluated in this stage")

print("\n" + "=" * 90)
print("DATA QUALITY PROFILING COMPLETED")
print("=" * 90)
