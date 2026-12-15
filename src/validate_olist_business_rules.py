from pathlib import Path
import pandas as pd

DATA = Path("data/external/olist/archive")

def load(filename):
    return pd.read_csv(
        DATA / filename,
        encoding="utf-8-sig"
    )

print("=" * 80)
print("CUSTOMER360 | BUSINESS-RULE VALIDATION")
print("=" * 80)

# 1. Order statuses
orders = load("olist_orders_dataset.csv")

print("\n1. ORDER STATUS DISTRIBUTION")
print(orders["order_status"].value_counts(dropna=False).to_string())

# 2. Review scores
reviews = load("olist_order_reviews_dataset.csv")
scores = pd.to_numeric(reviews["review_score"], errors="coerce")

print("\n2. REVIEW SCORE VALIDATION")
print("Minimum:", scores.min())
print("Maximum:", scores.max())
print("Missing or invalid:", scores.isna().sum())
print("Outside 1-5:", ((scores < 1) | (scores > 5)).sum())

# 3. Payment types and values
payments = load("olist_order_payments_dataset.csv")
payment_values = pd.to_numeric(
    payments["payment_value"], errors="coerce"
)
installments = pd.to_numeric(
    payments["payment_installments"], errors="coerce"
)

print("\n3. PAYMENT VALIDATION")
print("Payment types:")
print(payments["payment_type"].value_counts(dropna=False).to_string())
print("Negative payment values:", (payment_values < 0).sum())
print("Zero payment values:", (payment_values == 0).sum())
print("Invalid payment values:", payment_values.isna().sum())
print("Non-positive installments:", (installments <= 0).sum())
print("Invalid installments:", installments.isna().sum())

# 4. Order item prices and freight
items = load("olist_order_items_dataset.csv")
prices = pd.to_numeric(items["price"], errors="coerce")
freight = pd.to_numeric(items["freight_value"], errors="coerce")

print("\n4. ORDER ITEM VALIDATION")
print("Negative prices:", (prices < 0).sum())
print("Zero prices:", (prices == 0).sum())
print("Negative freight:", (freight < 0).sum())
print("Zero freight:", (freight == 0).sum())
print("Invalid prices:", prices.isna().sum())
print("Invalid freight:", freight.isna().sum())

# 5. Geolocation coordinate bounds
geo = load("olist_geolocation_dataset.csv")
latitude = pd.to_numeric(geo["geolocation_lat"], errors="coerce")
longitude = pd.to_numeric(geo["geolocation_lng"], errors="coerce")

invalid_coordinates = (
    latitude.isna()
    | longitude.isna()
    | ~latitude.between(-90, 90)
    | ~longitude.between(-180, 180)
)

print("\n5. GEOLOCATION VALIDATION")
print("Invalid coordinates:", invalid_coordinates.sum())
print("Latitude range:", latitude.min(), "to", latitude.max())
print("Longitude range:", longitude.min(), "to", longitude.max())

# 6. Product dimensions
products = load("olist_products_dataset.csv")

dimension_columns = [
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

print("\n6. PRODUCT DIMENSION VALIDATION")

for column in dimension_columns:
    values = pd.to_numeric(products[column], errors="coerce")
    print(
        f"{column}: negative={int((values < 0).sum())}, "
        f"zero={int((values == 0).sum())}, "
        f"missing_or_invalid={int(values.isna().sum())}"
    )

print("\n" + "=" * 80)
print("BUSINESS-RULE VALIDATION COMPLETED")
print("=" * 80)
