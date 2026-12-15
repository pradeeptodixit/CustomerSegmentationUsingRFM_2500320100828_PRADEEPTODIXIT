from pathlib import Path
import pandas as pd

SOURCE = Path("data/external/olist/archive/olist_geolocation_dataset.csv")
OUTPUT_DIR = Path("data/processed/olist")
OUTPUT = OUTPUT_DIR / "geolocation_zip_lookup.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("CUSTOMER360 | GEOLOCATION POSTAL-CODE AGGREGATION")
print("=" * 80)

geo = pd.read_csv(
    SOURCE,
    usecols=[
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state"
    ],
    dtype={
        "geolocation_zip_code_prefix": "string",
        "geolocation_city": "string",
        "geolocation_state": "string"
    },
    encoding="utf-8-sig"
)

geo["latitude"] = pd.to_numeric(
    geo["geolocation_lat"], errors="coerce"
)

geo["longitude"] = pd.to_numeric(
    geo["geolocation_lng"], errors="coerce"
)

# Broad geographic screening bounds for Brazil.
geo["coordinate_valid"] = (
    geo["latitude"].between(-34, 6)
    & geo["longitude"].between(-75, -32)
)

geo["coordinate_anomaly"] = ~geo["coordinate_valid"]

def most_frequent(series):
    values = series.dropna().astype("string")
    if values.empty:
        return pd.NA
    return values.mode().iloc[0]

# Calculate geographic statistics using only coordinates
# that pass the broad Brazil bounding-box check.
valid_geo = geo.loc[geo["coordinate_valid"]].copy()

coordinates = (
    valid_geo.groupby("geolocation_zip_code_prefix")
    .agg(
        latitude_median=("latitude", "median"),
        longitude_median=("longitude", "median")
    )
)

# Calculate source coverage and descriptive information
# from all original records, including flagged anomalies.
summary = (
    geo.groupby("geolocation_zip_code_prefix")
    .agg(
        primary_city=("geolocation_city", most_frequent),
        primary_state=("geolocation_state", most_frequent),
        record_count=("geolocation_zip_code_prefix", "size"),
        valid_coordinate_count=("coordinate_valid", "sum"),
        anomaly_count=("coordinate_anomaly", "sum"),
        distinct_city_count=("geolocation_city", "nunique"),
        distinct_state_count=("geolocation_state", "nunique")
    )
)

lookup = summary.join(coordinates, how="left").reset_index()

# Stable column order
lookup = lookup[
    [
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
]

# Validation checks
assert lookup["geolocation_zip_code_prefix"].is_unique
assert lookup["record_count"].sum() == len(geo)
assert lookup["anomaly_count"].sum() == int(
    geo["coordinate_anomaly"].sum()
)
assert (
    lookup["valid_coordinate_count"]
    + lookup["anomaly_count"]
).equals(lookup["record_count"])

lookup.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

print(f"\nOriginal records: {len(geo):,}")
print(f"Unique postal prefixes: {len(lookup):,}")
print(f"Valid coordinate records: {int(geo['coordinate_valid'].sum()):,}")
print(f"Flagged coordinate anomalies: {int(geo['coordinate_anomaly'].sum()):,}")
print(f"Total records represented: {int(lookup['record_count'].sum()):,}")

print("\nLOOKUP VALIDATION")
print("Unique postal prefixes:", lookup["geolocation_zip_code_prefix"].is_unique)
print("Record counts reconcile:", lookup["record_count"].sum() == len(geo))
print("Prefixes without valid coordinates:", int(lookup["latitude_median"].isna().sum()))

print("\nSAMPLE LOOKUP RECORDS")
print(lookup.head(10).to_string(index=False))

print("\nOUTPUT FILE")
print(OUTPUT.resolve())

print("\n" + "=" * 80)
print("GEOLOCATION AGGREGATION COMPLETED")
print("=" * 80)
