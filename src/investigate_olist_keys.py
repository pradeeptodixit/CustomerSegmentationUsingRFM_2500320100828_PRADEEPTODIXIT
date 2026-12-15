from pathlib import Path
import pandas as pd

DATA = Path("data/external/olist/archive")

products = pd.read_csv(
    DATA / "olist_products_dataset.csv",
    dtype="string",
    encoding="utf-8-sig"
)

translations = pd.read_csv(
    DATA / "product_category_name_translation.csv",
    dtype="string",
    encoding="utf-8-sig"
)

translation_names = set(
    translations["product_category_name"].dropna()
)

product_categories = products["product_category_name"]

unmatched = (
    product_categories.notna()
    & ~product_categories.isin(translation_names)
)

print("=" * 80)
print("CUSTOMER360 | UNMATCHED PRODUCT CATEGORY INVESTIGATION")
print("=" * 80)

print(f"\nTotal products: {len(products):,}")
print(f"Products with missing categories: {product_categories.isna().sum():,}")
print(f"Products with unmatched categories: {unmatched.sum():,}")

print("\nUNMATCHED CATEGORY DETAILS:")

details = (
    products.loc[unmatched, "product_category_name"]
    .value_counts()
    .rename_axis("category")
    .reset_index(name="product_count")
)

if details.empty:
    print("No unmatched categories.")
else:
    print(details.to_string(index=False))

print("\n" + "=" * 80)
print("REVIEW ID DUPLICATE INVESTIGATION")
print("=" * 80)

reviews = pd.read_csv(
    DATA / "olist_order_reviews_dataset.csv",
    usecols=["review_id", "order_id"],
    dtype="string",
    encoding="utf-8-sig"
)

review_counts = reviews.groupby("review_id")["order_id"].nunique()

duplicate_ids = review_counts[review_counts > 1]

print(f"Total review records: {len(reviews):,}")
print(f"Distinct review IDs: {reviews['review_id'].nunique():,}")
print(f"Review IDs associated with multiple orders: {len(duplicate_ids):,}")
print(f"Records belonging to repeated review IDs: {int(duplicate_ids.sum()):,}")

print("\n" + "=" * 80)
print("INVESTIGATION COMPLETED")
print("=" * 80)
