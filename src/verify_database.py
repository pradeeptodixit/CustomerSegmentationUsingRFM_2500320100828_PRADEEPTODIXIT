from pathlib import Path
import sqlite3

DB = Path("data/processed/customer360.db")

print("=" * 75)
print("CUSTOMER360 | DATABASE VERIFICATION")
print("=" * 75)

print("\nDatabase exists:", DB.exists())
print("Database size:", f"{DB.stat().st_size:,} bytes")

with sqlite3.connect(DB) as conn:

    print("\nSQLite version:")
    print(sqlite3.sqlite_version)

    print("\nDatabase tables:")

    tables = conn.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    for (name,) in tables:
        print("-", name)

    print("\nEmpty staging table verification:")

    for (name,) in tables:
        if name.startswith("stg_"):
            count = conn.execute(
                f'SELECT COUNT(*) FROM "{name}"'
            ).fetchone()[0]

            print(f"{name}: {count:,} rows")

    print("\nForeign key setting:")
    print(conn.execute("PRAGMA foreign_keys").fetchone()[0])

    print("\nIntegrity:")
    print(conn.execute("PRAGMA integrity_check").fetchone()[0])

print("\n" + "=" * 75)
print("VERIFICATION COMPLETED")
print("=" * 75)
