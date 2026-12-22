"""Generate a sample users.csv, import it into SQLite, and verify the rows.

Assumptions:
- The CSV is generated fresh on each run so the data is deterministic and
  self-contained (no external input file required).
- Parameterized queries are used for every insert to prevent SQL injection.
- Re-running recreates the table so stale rows do not accumulate.
"""

import csv
import os
import sqlite3
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "users.csv")
DB_PATH = os.path.join(BASE_DIR, "users.db")

SAMPLE_USERS = [
    ("Alice Johnson", "alice.johnson@example.com", "Security Analyst"),
    ("Bob Smith", "bob.smith@example.com", "DevOps Engineer"),
    ("Charlie Lee", "charlie.lee@example.com", "AI Researcher"),
    ("Diana Prince", "diana.prince@example.com", "SOC Lead"),
    ("Ethan Hunt", "ethan.hunt@example.com", "Penetration Tester"),
    ("Fiona Gallagher", "fiona.gallagher@example.com", "Data Engineer"),
    ("George Miller", "george.miller@example.com", "Cloud Architect"),
    ("Hannah Baker", "hannah.baker@example.com", "ML Engineer"),
]


def generate_csv(csv_path: str = CSV_PATH) -> None:
    """Write the sample users CSV file."""
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["name", "email", "role"])
        writer.writerows(SAMPLE_USERS)


def import_csv(csv_path: str, db_path: str) -> int:
    """Read CSV and insert rows into SQLite using parameterized queries."""
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        # Idempotent: recreate the table so IDs restart at 1 on every run.
        cursor.execute("DROP TABLE IF EXISTS users")
        cursor.execute(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                role TEXT NOT NULL
            )
            """
        )

        with open(csv_path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            rows = [(r["name"], r["email"], r["role"]) for r in reader]

        cursor.executemany(
            "INSERT INTO users (name, email, role) VALUES (?, ?, ?)", rows
        )
        conn.commit()
        return len(rows)
    except (sqlite3.Error, OSError, KeyError) as exc:
        print(f"[ERROR] Failed to import CSV: {exc}", file=sys.stderr)
        conn.rollback()
        return 0
    finally:
        conn.close()


def query_users(db_path: str = DB_PATH) -> list[tuple]:
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, role FROM users ORDER BY id")
        return cursor.fetchall()
    finally:
        conn.close()


def main() -> None:
    generate_csv()
    print(f"Generated sample CSV: {CSV_PATH} ({len(SAMPLE_USERS)} records)")

    inserted = import_csv(CSV_PATH, DB_PATH)
    if inserted == 0:
        print("No rows inserted; aborting.")
        sys.exit(1)

    print(f"Inserted {inserted} rows into {DB_PATH}")

    print("\nVerified rows from database:")
    print(f"{'ID':<4}{'Name':<20}{'Email':<32}{'Role':<22}")
    print("-" * 78)
    for row in query_users():
        rid, name, email, role = row
        print(f"{rid:<4}{name:<20}{email:<32}{role:<22}")


if __name__ == "__main__":
    main()
