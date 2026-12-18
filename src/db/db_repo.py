import sqlite3

from src.db.database_manager import DatabaseManager
from src.utils.security import hash_password, verify_password


class Database(DatabaseManager):
    def __init__(self, *args):
        super().__init__(*args)
        self.create_tables()

    def create_tables(self):
        """Creates the default database tables."""

        users_table_script = """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """
        self.execute_script(users_table_script)

        lists_table_script = """
            CREATE TABLE IF NOT EXISTS lists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, name),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );
        """
        self.execute_script(lists_table_script)

        items_table_script = """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                list_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                is_done INTEGER NOT NULL DEFAULT 0, -- 0 = open, 1 = done
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (list_id) REFERENCES lists(id) ON DELETE CASCADE
            );
        """
        self.execute_script(items_table_script)

    def create_user(self, email: str, password: str) -> dict:
        """Used with register_user."""
        query = """
            INSERT INTO users (email, password_hash) VALUES (?, ?)
        """
        email = email.strip().lower()
        if not email or not password:
            return {"ok": False, "error": "Email and password are required."}
        password_hash = hash_password(password)
        try:
            row_id = self.execute_query(query, (email, password_hash))
            return {"ok": True, "data": {"id": row_id, "email": email}}
        except sqlite3.IntegrityError:
            return {"ok": False, "error": "Email already exists."}

    def get_user(self, email: str, password: str) -> dict:
        """Used with login_user."""
        email = email.strip().lower()
        if not email or not password:
            return {"ok": False, "error": "Email and password are required."}

        pending_query = """
            SELECT id, email, password_hash FROM users WHERE email = ?
        """
        users = self.fetch_all(pending_query, (email,))

        for user_dict in users:
            try:
                if verify_password(password, user_dict["password_hash"]):
                    return {
                        "ok": True,
                        "data": {"id": user_dict["id"], "email": user_dict["email"]},
                    }
            except (KeyError, TypeError):
                return {"ok": False, "error": "An error occurred on the server."}
        return {"ok": False, "error": "Invalid email or password."}

    def get_user_by_id(self, id: str | int) -> dict:
        """Used with get_user_by_id."""
        pending_query = """
            SELECT id, email FROM users WHERE id = ?
        """
        try:
            user_dict = self.fetch_one(pending_query, (id,))
            if not user_dict:
                return {"ok": False, "error": "User not found."}
            return {
                "ok": True,
                "data": {"id": user_dict["id"], "email": user_dict["email"]},
            }
        except sqlite3.Error:
            return {"ok": False, "error": "An error occurred on the server."}

    def get_lists(self, user_id: str | int) -> dict:
        query = """
            SELECT id, name FROM lists WHERE user_id = ? ORDER BY id ASC
        """
        try:
            lists = self.fetch_all(query, (user_id,))
            all_lists = [{"id": row["id"], "name": row["name"]} for row in lists]
            return {"ok": True, "data": all_lists}
        except sqlite3.Error:
            return {"ok": False, "error": "An error occurred on the server."}

    def create_list(self, user_id: str | int, name: str) -> dict:
        query = """
            INSERT INTO lists (user_id, name) VALUES (?, ?)
        """
        name = name.strip()
        if not name:
            return {"ok": False, "error": "List name cannot be empty."}

        try:
            row_id = self.execute_query(query, (user_id, name))
            return {"ok": True, "data": {"id": row_id, "name": name}}
        except sqlite3.IntegrityError:
            return {"ok": False, "error": "A list with that name already exists."}

    def rename_list(self, user_id: str | int, list_id: str | int, name: str) -> dict:
        query = """
            UPDATE lists SET name = ? WHERE user_id = ? AND id = ?
        """
        name = name.strip()
        if not name:
            return {"ok": False, "error": "List name cannot be empty."}
        try:
            self.execute_query(query, (name, user_id, list_id))
            return {"ok": True, "data": {"id": list_id, "name": name}}
        except sqlite3.IntegrityError:
            return {"ok": False, "error": "A list with that name already exists."}

    def delete_list(self, user_id: str | int, list_id: str | int) -> dict:
        query = """
            DELETE FROM lists WHERE user_id = ? AND id = ?
        """
        try:
            self.execute_query(query, (user_id, list_id))
            return {"ok": True, "data": None}
        except sqlite3.Error:
            return {"ok": False, "error": "Unable to delete list."}

    def get_items(self, user_id: int, list_id: int) -> dict:
        query = """
            SELECT items.id, items.list_id, items.text, items.is_done
            FROM items
            JOIN lists ON lists.id = items.list_id
            WHERE lists.user_id = ? AND items.list_id = ?
            ORDER BY items.id ASC
        """
        try:
            rows = self.fetch_all(query, (user_id, list_id))
            all_items = [
                {
                    "id": row["id"],
                    "list_id": row["list_id"],
                    "text": row["text"],
                    "is_done": bool(row["is_done"]),
                }
                for row in rows
            ]
            return {"ok": True, "data": all_items}
        except sqlite3.Error:
            return {"ok": False, "error": "An error occurred on the server."}

    def create_item(self, user_id: int, list_id: int, text: str) -> dict:
        query = """
            INSERT INTO items (list_id, text)
            SELECT id, ?
            FROM lists
            WHERE id = ? AND user_id = ?
        """
        text = text.strip()
        if not text:
            return {"ok": False, "error": "Text cannot be empty."}

        try:
            row_id = self.execute_query(query, (text, list_id, user_id))
            if not row_id:
                return {
                    "ok": False,
                    "error": "List not found or does not belong to user.",
                }
            return {
                "ok": True,
                "data": {
                    "id": row_id,
                    "list_id": list_id,
                    "text": text,
                    "is_done": False,
                },
            }
        except sqlite3.IntegrityError:
            return {"ok": False, "error": "Unable to create item."}

    def toggle_item(self, user_id: int, item_id: int, is_done: bool) -> dict:
        query = """
            UPDATE items
            SET is_done = ?
            WHERE id = ?
              AND EXISTS (
                  SELECT 1 FROM lists
                  WHERE lists.id = items.list_id AND lists.user_id = ?
              )
        """
        try:
            self.execute_query(query, (int(is_done), item_id, user_id))
            return {"ok": True, "data": {"id": item_id, "is_done": bool(is_done)}}
        except sqlite3.IntegrityError:
            return {"ok": False, "error": "Unable to update item."}

    def update_item_text(self, user_id: int, item_id: int, text: str) -> dict:
        query = """
            UPDATE items
            SET text = ?
            WHERE id = ?
              AND EXISTS (
                  SELECT 1 FROM lists
                  WHERE lists.id = items.list_id AND lists.user_id = ?
              )
        """
        text = text.strip()
        if not text:
            return {"ok": False, "error": "Item text cannot be empty."}
        try:
            self.execute_query(query, (text, item_id, user_id))
            return {"ok": True, "data": {"id": item_id, "text": text}}
        except sqlite3.IntegrityError:
            return {"ok": False, "error": "Unable to update item text."}

    def delete_item(self, user_id: int, item_id: int) -> dict:
        query = """
            DELETE FROM items
            WHERE id = ?
              AND EXISTS (
                  SELECT 1 FROM lists
                  WHERE lists.id = items.list_id AND lists.user_id = ?
              )
        """
        try:
            self.execute_query(query, (item_id, user_id))
            return {"ok": True, "data": None}
        except sqlite3.Error:
            return {"ok": False, "error": "Unable to delete item."}
