from pathlib import Path
import pandas as pd

DATA = Path("data/external/olist/archive")
CHUNK = 100_000

def load_keys(filename, column):
    values = set()
    path = DATA / filename

    for part in pd.read_csv(
        path, usecols=[column], dtype="string",
        chunksize=CHUNK, encoding="utf-8-sig"
    ):
        values.update(part[column].dropna().tolist())

    return values


def check_relationship(filename, child_column, parent_values):
    total = nulls = orphans = 0

    for part in pd.read_csv(
        DATA / filename,
        usecols=[child_column],
        dtype="string",
        chunksize=CHUNK,
        encoding="utf-8-sig"
    ):
        values = part[child_column]
        nulls += int(values.isna().sum())
        total += len(values)
        orphans += int(
            (~values.isna() & ~values.isin(parent_values)).sum()
        )

    print(
        f"{filename} | {child_column}: "
        f"rows={total:,}, nulls={nulls:,}, orphans={orphans:,}"
    )


print("=" * 90)
print("CUSTOMER360 | RELATIONSHIP AND KEY VALIDATION")
print("=" * 90)

print("\n1. BUILDING PARENT KEY SETS")

customers = load_keys("olist_customers_dataset.csv", "customer_id")
orders = load_keys("olist_orders_dataset.csv", "order_id")
products = load_keys("olist_products_dataset.csv", "product_id")
sellers = load_keys("olist_sellers_dataset.csv", "seller_id")
categories = load_keys(
    "product_category_name_translation.csv",
    "product_category_name"
)

print(f"Unique customer IDs: {len(customers):,}")
print(f"Unique order IDs: {len(orders):,}")
print(f"Unique product IDs: {len(products):,}")
print(f"Unique seller IDs: {len(sellers):,}")
print(f"Translated categories: {len(categories):,}")

print("\n2. FOREIGN KEY RELATIONSHIP CHECKS")

check_relationship(
    "olist_orders_dataset.csv", "customer_id", customers
)

check_relationship(
    "olist_order_items_dataset.csv", "order_id", orders
)

check_relationship(
    "olist_order_items_dataset.csv", "product_id", products
)

check_relationship(
    "olist_order_items_dataset.csv", "seller_id", sellers
)

check_relationship(
    "olist_order_payments_dataset.csv", "order_id", orders
)

check_relationship(
    "olist_order_reviews_dataset.csv", "order_id", orders
)

check_relationship(
    "olist_products_dataset.csv", "product_category_name", categories
)

print("\n3. CUSTOMER IDENTITY CARDINALITY")

unique_customers = set()

for part in pd.read_csv(
    DATA / "olist_customers_dataset.csv",
    usecols=["customer_unique_id"],
    dtype="string",
    chunksize=CHUNK,
    encoding="utf-8-sig"
):
    unique_customers.update(
        part["customer_unique_id"].dropna().tolist()
    )

print(f"Customer records: {len(customers):,}")
print(f"Unique customer identities: {len(unique_customers):,}")
print(f"Repeated identity records: {len(customers) - len(unique_customers):,}")

print("\n4. REVIEW COMPOSITE KEY VALIDATION")

review_pairs = set()
duplicate_pairs = 0
null_pairs = 0

for part in pd.read_csv(
    DATA / "olist_order_reviews_dataset.csv",
    usecols=["review_id", "order_id"],
    dtype="string",
    chunksize=CHUNK,
    encoding="utf-8-sig"
):
    for review_id, order_id in zip(
        part["review_id"], part["order_id"]
    ):
        if pd.isna(review_id) or pd.isna(order_id):
            null_pairs += 1
            continue

        pair = (review_id, order_id)

        if pair in review_pairs:
            duplicate_pairs += 1
        else:
            review_pairs.add(pair)

print(f"Unique review/order pairs: {len(review_pairs):,}")
print(f"Duplicate review/order pairs: {duplicate_pairs:,}")
print(f"Null review/order pairs: {null_pairs:,}")

print("\n5. GEOLOCATION POSTAL CODE ANALYSIS")

zip_codes = set()
geo_rows = 0

for part in pd.read_csv(
    DATA / "olist_geolocation_dataset.csv",
    usecols=["geolocation_zip_code_prefix"],
    dtype="string",
    chunksize=CHUNK,
    encoding="utf-8-sig"
):
    geo_rows += len(part)
    zip_codes.update(
        part["geolocation_zip_code_prefix"].dropna().tolist()
    )

print(f"Geolocation records: {geo_rows:,}")
print(f"Distinct postal code prefixes: {len(zip_codes):,}")
print(f"Repeated postal-code records: {geo_rows - len(zip_codes):,}")

print("\n" + "=" * 90)
print("RELATIONSHIP VALIDATION COMPLETED")
print("=" * 90)
