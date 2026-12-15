from pathlib import Path
import pandas as pd

DATA = Path("data/external/olist/archive")

geo = pd.read_csv(
    DATA / "olist_geolocation_dataset.csv",
    encoding="utf-8-sig"
)

latitude = pd.to_numeric(geo["geolocation_lat"], errors="coerce")
longitude = pd.to_numeric(geo["geolocation_lng"], errors="coerce")

# Approximate bounding box for Brazil.
# These bounds are intentionally broad.
inside_brazil = (
    latitude.between(-34, 6)
    & longitude.between(-75, -32)
)

outside_brazil = ~inside_brazil

print("=" * 75)
print("CUSTOMER360 | GEOLOCATION ANOMALY INVESTIGATION")
print("=" * 75)

print(f"\nTotal geolocation records: {len(geo):,}")
print(f"Inside approximate Brazil bounds: {inside_brazil.sum():,}")
print(f"Outside approximate Brazil bounds: {outside_brazil.sum():,}")

print("\nOUTSIDE-BOUND RECORDS:")

if outside_brazil.any():
    print(
        geo.loc[
            outside_brazil,
            [
                "geolocation_zip_code_prefix",
                "geolocation_lat",
                "geolocation_lng",
                "geolocation_city",
                "geolocation_state"
            ]
        ].head(15).to_string(index=False)
    )
else:
    print("No records outside approximate Brazil bounds.")

print("\nSTATE DISTRIBUTION OF OUTSIDE RECORDS:")

if outside_brazil.any():
    print(
        geo.loc[outside_brazil, "geolocation_state"]
        .value_counts(dropna=False)
        .to_string()
    )

print("\n" + "=" * 75)
print("INVESTIGATION COMPLETED")
print("=" * 75)
