from src.db.connection import get_db_path  # , init_db
from src.db.db_repo import Database

db_path = get_db_path()
db = Database(db_path)


def register_user(email: str, password: str) -> dict:
    return db.create_user(email, password)


def login_user(email: str, password: str) -> dict:
    return db.get_user(email, password)


def get_user_by_id(user_id: int) -> dict:
    return db.get_user_by_id(user_id)
