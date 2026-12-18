import sqlite3
from contextlib import contextmanager

import logging
logger = logging.getLogger(__name__)

class DatabaseManager:
    """A clean, robust database manager for SQLite3 in Python."""
    
    def __init__(self, db_name: str):
        self.db_name = db_name

    @contextmanager
    def _get_connection(self):
        """Context manager for handling database connections and transactions safely."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_name, timeout=3.0)
            # Enable dictionary-like access for rows if desired
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("PRAGMA busy_timeout=3000")
            conn.execute("PRAGMA foreign_keys=ON")
            yield conn
            conn.commit()
        except sqlite3.IntegrityError as e:
            if conn is not None:
                try:
                    conn.rollback()
                except sqlite3.Error:
                    logging.exception("Database rollback failed for %s", self.db_name)
            logger.warning("Database integrity constraint failed for %s: %s", self.db_name, e)
            raise
        except Exception as e:
            if conn is not None:
                try:
                    conn.rollback()
                except sqlite3.Error:
                    logging.exception("Database rollback failed for %s", self.db_name)
            logging.exception("Database operation failed for %s: %s", self.db_name, e)
            raise
        finally:
            if conn is not None:
                conn.close()

    def execute_script(self, script: str):
        """Execute a multi-statement SQL script (e.g., table creation)."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.executescript(script)
            logging.info("Script executed successfully.")

    def execute_query(self, query: str, params: tuple = ()) -> int | None:
        """Execute a write query and return its inserted row ID, if available."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            logging.info(f"Query executed successfully: {query[:50]}...")
            return cursor.lastrowid

    def fetch_all(self, query: str, params: tuple = ()) -> list:
        """Fetch all rows from a SELECT query."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            # Convert sqlite3.Row objects to standard dictionaries
            return [dict(row) for row in cursor.fetchall()]

    def stream_rows(self, query: str, params: tuple = ()):
        """Yield rows one by one (Memory efficient version of fetch_all)."""
        # 1. Open the connection
        conn = self._get_connection() 
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            # 2. Yield one dictionary at a time
            for row in cursor:
                yield dict(row)
                
        finally:
            # 3. Only close the connection AFTER the loop is completely done
            conn.close()

    def fetch_one(self, query: str, params: tuple = ()) -> dict | None:
        """Fetch a single row from a SELECT query."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None