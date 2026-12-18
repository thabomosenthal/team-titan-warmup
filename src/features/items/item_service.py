from src.db.connection import get_db_path  # , init_db
from src.db.db_repo import Database

db_path = get_db_path()
db = Database(db_path)


def get_items(user_id: int, list_id: int) -> dict:
    return db.get_items(user_id, list_id)


def create_item(user_id: int, list_id: int, text: str) -> dict:
    return db.create_item(user_id, list_id, text)


def toggle_item(user_id: int, item_id: int, is_done: bool) -> dict:
    return db.toggle_item(user_id, item_id, is_done)


def delete_item(user_id: int, item_id: int) -> dict:
    return db.delete_item(user_id, item_id)


def update_item_text(user_id: int, item_id: int, text: str) -> dict:
    return db.update_item_text(user_id, item_id, text)
