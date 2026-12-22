import requests
import sqlite3
import logging
from typing import List, Dict

# Configure logging to output to console and file for audit trails
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BookManager:
    """
    A robust class to manage book data from an external API and store it in SQLite.
    Handles connection lifecycle, error recovery, and data integrity.
    """

    def __init__(self, db_name: str = "books.db"):
        self.db_name = db_name
        self.conn = None
        # Using OpenLibrary API which is stable and public
        self.api_url = "https://openlibrary.org/search.json?title=python&limit=5"

    def connect_db(self):
        """Establishes a secure connection and ensures schema exists."""
        try:
            # Check if DB exists, create if not
            self.conn = sqlite3.connect(self.db_name)
            cursor = self.conn.cursor()

            # Create table with strict constraints
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL DEFAULT 'Unknown',
                    year INTEGER
                )
            ''')
            self.conn.commit()
            logger.info(f"Database '{self.db_name}' connected and verified.")
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to database: {e}")
            raise

    def fetch_books(self) -> List[Dict]:
        """
        Fetches book data from the API.
        Returns a list of dictionaries or empty list on failure.
        """
        logger.info(f"Fetching data from API: {self.api_url}")
        try:
            response = requests.get(self.api_url, timeout=10)
            response.raise_for_status()  # Raises HTTPError for 4xx/5xx responses

            data = response.json()
            docs = data.get('docs', [])

            books = []
            for doc in docs:
                # 'title' is a string in OpenLibrary's API; 'author_name' is a list
                title = doc.get('title') or 'Unknown'
                if isinstance(title, list):
                    title = title[0] if title else 'Unknown'

                authors = doc.get('author_name', ['Unknown'])

                book_data = {
                    'title': title,
                    'author': authors[0] if authors else 'Unknown',
                    'year': doc.get('first_publish_year')
                }
                books.append(book_data)

            logger.info(f"Successfully fetched {len(books)} books.")
            return books

        except requests.exceptions.Timeout:
            logger.warning("API request timed out.")
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP Error during API fetch: {e}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error during API fetch: {e}")
        except ValueError as e:
            logger.error(f"JSON decoding error: {e}")

        return []

    def store_books(self, books: List[Dict]):
        """
        Inserts books into SQLite using parameterized queries to prevent SQL injection.
        Uses transactions for atomicity.
        """
        if not self.conn:
            raise Exception("Database is not connected")

        cursor = self.conn.cursor()
        inserted_count = 0

        for book in books:
            try:
                # Parameterized query: ? placeholders prevent SQL injection
                cursor.execute(
                    "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
                    (book['title'], book['author'], book['year'])
                )
                inserted_count += 1
            except sqlite3.IntegrityError as e:
                # Handle duplicates or constraint violations gracefully
                logger.warning(f"Skipped duplicate or invalid record: {book} - Reason: {e}")
            except sqlite3.Error as e:
                logger.error(f"Database error while inserting {book}: {e}")

        self.conn.commit()
        logger.info(f"Successfully stored {inserted_count} records.")

    def display_books(self):
        """Retrieves and displays all books in a formatted table."""
        if not self.conn:
            raise Exception("Database is not connected")

        cursor = self.conn.cursor()
        cursor.execute("SELECT id, title, author, year FROM books ORDER BY id ASC")
        rows = cursor.fetchall()

        if not rows:
            print("\nNo books found in database.")
            return

        # Print header
        print(f"\n{'ID':<5} {'Title':<40} {'Author':<25} {'Year':<6}")
        print("-" * 80)

        for row in rows:
            print(f"{row[0]:<5} {str(row[1]):<40} {str(row[2]):<25} {str(row[3]):<6}")

        print("-" * 80)

    def cleanup(self):
        """Ensures database connection is closed properly."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed.")


# --- Execution Block ---
if __name__ == "__main__":
    manager = BookManager()
    try:
        manager.connect_db()
        books = manager.fetch_books()

        if books:
            manager.store_books(books)
            manager.display_books()
        else:
            logger.warning("No books were retrieved. Database remains unchanged.")

    except Exception as e:
        logger.critical(f"Fatal error in main execution: {e}")
    finally:
        manager.cleanup()