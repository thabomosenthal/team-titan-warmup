from src.db.db_repo import Database, DB_PATH

db = Database(DB_PATH)

def register_user(email: str, password: str) -> dict:
      return db.create_user(email, password)

def login_user(email: str, password: str) -> dict:
    return db.get_user(email, password)

def get_user_by_id(user_id: int) -> dict:
    return get_user_by_id(user_id)
