import logging
import os
import sqlite3
from contextlib import contextmanager

import streamlit as st

try:
    import libsql_client
except ImportError:
    libsql_client = None

logger = logging.getLogger(__name__)


def _get_turso_config() -> tuple[str | None, str | None]:
    """Read Turso credentials from environment variables or Streamlit secrets."""
    url = os.getenv("TURSO_DATABASE_URL")
    token = os.getenv("TURSO_AUTH_TOKEN")

    if not url:
        try:
            url = st.secrets.get("TURSO_DATABASE_URL")
            token = token or st.secrets.get("TURSO_AUTH_TOKEN")
        except (FileNotFoundError, KeyError):
            pass

    if url and url.startswith("libsql://"):
        url = url.replace("libsql://", "https://", 1)

    return url, token


class DatabaseManager:
    """Database manager supporting Turso (libSQL) with local SQLite3 fallback."""

    def __init__(self, db_name: str):
        self.db_name = db_name
        self.turso_url, self.turso_token = _get_turso_config()
        self.use_turso = bool(self.turso_url and libsql_client is not None)

        if self.turso_url and libsql_client is None:
            logger.warning(
                "TURSO_DATABASE_URL is set, but libsql-client is not installed. "
                "Falling back to local SQLite: %s",
                self.db_name,
            )

    @contextmanager
    def _get_turso_client(self):
        """Context manager for handling synchronous Turso HTTP client connections."""
        if libsql_client is None:
            raise RuntimeError(
                "libsql-client is not installed. Install it to use Turso."
            )
        client = None
        try:
            client = libsql_client.create_client_sync(
                url=self.turso_url,
                auth_token=self.turso_token,
            )
            yield client
        except Exception as e:
            msg = str(e)
            if (
                "UNIQUE constraint failed" in msg
                or "FOREIGN KEY constraint failed" in msg
            ):
                logger.warning("Turso integrity constraint failed: %s", e)
                raise sqlite3.IntegrityError(msg) from e
            logger.exception("Turso database operation failed")
            raise sqlite3.Error(msg) from e
        finally:
            if client is not None:
                client.close()

    @contextmanager
    def _get_connection(self):
        """Context manager for handling local SQLite3 connections and transactions safely."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_name, timeout=3.0)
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
                    logger.exception("Database rollback failed for %s", self.db_name)
            logger.warning(
                "Database integrity constraint failed for %s: %s", self.db_name, e
            )
            raise
        except Exception:
            if conn is not None:
                try:
                    conn.rollback()
                except sqlite3.Error:
                    logger.exception("Database rollback failed for %s", self.db_name)
            logger.exception("Database operation failed for %s", self.db_name)
            raise
        finally:
            if conn is not None:
                conn.close()

    @staticmethod
    def _result_set_to_dicts(rs) -> list[dict]:
        """Convert a libsql_client ResultSet into a list of standard dictionaries."""
        return [dict(zip(rs.columns, row)) for row in rs.rows]

    def execute_script(self, script: str):
        """Execute a multi-statement SQL script (e.g., table creation)."""
        if self.use_turso:
            statements = [s.strip() for s in script.split(";") if s.strip()]
            with self._get_turso_client() as client:
                client.batch(["PRAGMA foreign_keys=ON", *statements])
            logger.info("Turso script executed successfully.")
            return

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.executescript(script)
            logger.info("Script executed successfully.")

    def execute_query(self, query: str, params: tuple = ()) -> int | None:
        """Execute a write query and return its inserted row ID, if available."""
        if self.use_turso:
            with self._get_turso_client() as client:
                results = client.batch(
                    ["PRAGMA foreign_keys=ON", (query, list(params))]
                )
                logger.info("Turso query executed successfully: %s...", query[:50])
                return results[1].last_insert_rowid

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            logger.info("Query executed successfully: %s...", query[:50])
            return cursor.lastrowid

    def fetch_all(self, query: str, params: tuple = ()) -> list:
        """Fetch all rows from a SELECT query."""
        if self.use_turso:
            with self._get_turso_client() as client:
                rs = client.execute(query, list(params))
                return self._result_set_to_dicts(rs)

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def stream_rows(self, query: str, params: tuple = ()):
        """Yield rows one by one (Memory efficient version of fetch_all)."""
        if self.use_turso:
            yield from self.fetch_all(query, params)
            return

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            for row in cursor:
                yield dict(row)

    def fetch_one(self, query: str, params: tuple = ()) -> dict | None:
        """Fetch a single row from a SELECT query."""
        if self.use_turso:
            with self._get_turso_client() as client:
                rs = client.execute(query, list(params))
                rows = self._result_set_to_dicts(rs)
                return rows[0] if rows else None

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            return dict(row) if row else None
