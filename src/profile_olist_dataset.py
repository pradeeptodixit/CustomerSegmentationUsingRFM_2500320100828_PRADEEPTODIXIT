from pathlib import Path
import csv

DATA_DIR = Path("data/external/olist/archive")

print("=" * 85)
print("CUSTOMER360 | OLIST DATASET PROFILING")
print("=" * 85)

files = sorted(DATA_DIR.glob("*.csv"))

if not files:
    raise SystemExit("ERROR: No CSV files found.")

print(f"\nCSV files detected: {len(files)}")

for file_path in files:
    print("\n" + "-" * 85)
    print(f"FILE: {file_path.name}")
    print(f"SIZE: {file_path.stat().st_size:,} bytes")

    total_rows = 0
    blank_rows = 0
    inconsistent_rows = 0

    try:
        with file_path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:

            reader = csv.reader(csv_file)

            header = next(reader, None)

            if header is None:
                print("STATUS: EMPTY FILE")
                continue

            expected_columns = len(header)

            for row in reader:
                if not row or all(not value.strip() for value in row):
                    blank_rows += 1
                    continue

                total_rows += 1

                if len(row) != expected_columns:
                    inconsistent_rows += 1

            print(f"COLUMNS: {expected_columns}")
            print(f"HEADERS: {header}")
            print(f"DATA ROWS: {total_rows:,}")
            print(f"BLANK ROWS: {blank_rows:,}")
            print(f"INCONSISTENT ROWS: {inconsistent_rows:,}")

    except Exception as error:
        print(f"ERROR: {type(error).__name__}: {error}")

print("\n" + "=" * 85)
print("DATASET PROFILING COMPLETED")
print("=" * 85)
