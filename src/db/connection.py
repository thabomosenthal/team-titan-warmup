import os
from pathlib import Path


def get_db_path() -> Path:
    db_path = Path(os.getenv("DATABASE_PATH") or "data/todo.db")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return db_path


def init_db():
    """Initializes the database by creating the necessary tables."""
    from src.db.db_repo import Database

    db_path = get_db_path()
    db = Database(db_path)
    db.create_tables()
