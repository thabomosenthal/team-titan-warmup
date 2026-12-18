from src.db.connection import get_db_path  # , init_db
from src.db.db_repo import Database

db_path = get_db_path()
db = Database(db_path)


def get_lists(user_id: int) -> dict:
    return db.get_lists(user_id)


def create_list(user_id: int, name: str) -> dict:
    return db.create_list(user_id, name)


def rename_list(user_id: int, list_id: int, name: str) -> dict:
    return db.rename_list(user_id, list_id, name)


def delete_list(user_id: int, list_id: int) -> dict:
    return db.delete_list(user_id, list_id)
