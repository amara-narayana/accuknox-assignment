"""Fetch books from the OpenLibrary REST API and store them in SQLite.

Assumptions:
- Network access to https://openlibrary.org is available.
- The API returns JSON with a "docs" list; each doc may omit fields, handled with defaults.
- Re-running the script recreates the table (idempotent) so stale data does not accumulate.
"""

import json
import os
import sqlite3
import sys

import requests

API_URL = "https://openlibrary.org/search.json?q=cybersecurity&limit=10"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "books.db")
TIMEOUT_SECONDS = 15


def fetch_books(url: str = API_URL) -> list[dict]:
    """Fetch and parse book records from OpenLibrary."""
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"[ERROR] Failed to fetch books from API: {exc}", file=sys.stderr)
        return []

    try:
        payload = response.json()
    except ValueError as exc:
        print(f"[ERROR] Invalid JSON response: {exc}", file=sys.stderr)
        return []

    docs = payload.get("docs", [])
    records = []
    for doc in docs:
        title = doc.get("title") or "Unknown Title"
        authors = doc.get("author_name") or []
        author = ", ".join(authors) if authors else "Unknown Author"
        year = doc.get("first_publish_year")
        records.append({"title": title, "author": author, "publication_year": year})

    return records


def store_books(records: list[dict], db_path: str = DB_PATH) -> None:
    """Create the books table and insert records using parameterized queries."""
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        # Idempotent: recreate the table so IDs restart at 1 on every run.
        cursor.execute("DROP TABLE IF EXISTS books")
        cursor.execute(
            """
            CREATE TABLE books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER
            )
            """
        )
        cursor.executemany(
            "INSERT INTO books (title, author, publication_year) VALUES (?, ?, ?)",
            [(r["title"], r["author"], r["publication_year"]) for r in records],
        )
        conn.commit()
    finally:
        conn.close()


def query_books(db_path: str = DB_PATH) -> list[tuple]:
    """Return all stored book rows."""
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, author, publication_year FROM books ORDER BY id")
        return cursor.fetchall()
    finally:
        conn.close()


def main() -> None:
    print(f"Fetching books from: {API_URL}")
    records = fetch_books()
    if not records:
        print("No records fetched; aborting.")
        sys.exit(1)

    store_books(records)
    print(f"Stored {len(records)} book records in {DB_PATH}")

    print("\nStored book records:")
    print(f"{'ID':<4}{'Title':<45}{'Author':<35}{'Year':<8}")
    print("-" * 92)
    for row in query_books():
        rid, title, author, year = row
        print(f"{rid:<4}{title[:43]:<45}{author[:33]:<35}{str(year) if year is not None else 'N/A':<8}")


if __name__ == "__main__":
    main()
