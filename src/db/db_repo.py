from src.db.database_manager import DatabaseManager
from src.utils.security import hash_password, verify_password

from pathlib import Path
import sqlite3
import tempfile

# Project root = two levels above src/db/database.py
DB_PATH = Path(__file__).resolve() / "database/todo.py"
print(DB_PATH)

class Database(DatabaseManager):
    def __init__(self, *args):
        super().__init__(*args)

        self.create_tables()

    def create_tables(self):
        """Creates the defailt database tables"""
        
        users_table_script = """
            CREATE TABLE IF NOT EXISTS users  (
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
                name TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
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
        """Used with register_user"""
        query = """
            INSERT INTO users (email, password_hash) VALUES (?, ?)
        """
        email = email.strip()
        if not email:
            return {'ok': False, 'error': 'Email cannot be empty'}
        password_hash = hash_password(password)
        try:
            row_id = self.execute_query(query, (email, password_hash,))

            return {'ok': True, 'data': {'id': row_id, 'email': email}}
        except sqlite3.IntegrityError:
            return {'ok': False, 'error': 'Email already exists'}

    def get_user(self, email: str, password: str) -> dict:
        """used with login user"""
        pending_query = """
            SELECT * FROM users WHERE email==?
        """
        param = (email,)
        users = self.fetch_all(pending_query, param)
        
        for user_dict in users:
            try:
                if user_dict['email'] == email and verify_password(password, user_dict['password_hash']):
                    return {
                        'ok': True, 'data': {'id': user_dict['id'], 'email': user_dict['email']}
                    }
            except (KeyError, TypeError):
                return {'ok': False, 'error': 'An error occured on the server'}
        return {'ok': False, 'error': 'Invalid email or password'}

    def get_user_by_id(self, id: str|int) -> dict:
        """used with get user by id"""
        pending_query = """
            SELECT * FROM users WHERE id==?
        """
        param = (id,)
        users = self.fetch_all(pending_query, param)
        
        try:
            for user_dict in users:
                return {
                    'ok': True, 'data': {'id': user_dict['id'], 'email': user_dict['email']}
                }
        except Exception:
                return {'ok': False, 'error': 'An error occured on the server'}
        return {'ok': False, 'error': 'User not found'}

    def get_lists(self, user_id: str|int) -> dict:
        """used with login user"""
        pending_query = """
            SELECT * FROM lists WHERE user_id==?
        """
        param = (user_id,)
        lists = self.fetch_all(pending_query, param)
        
        all_lists = []
        try:
            for lists_dict in lists:
                _temp_dict = {'id': lists_dict['id'], 'name': lists_dict['name']}
                all_lists.append(_temp_dict)
        except Exception:
            return {'ok': False, 'error': 'An error occured on the server'}

        return {'ok': True, 'data': all_lists}

    def create_list(self, user_id: str|int, name: str) -> dict:
        query = """
            INSERT INTO lists (user_id, name) VALUES (?, ?)
        """
        name = name.strip()
        if not name:
            return {'ok': False, 'error': 'name cannot be empty'}

        try:
            row_id = self.execute_query(query, (user_id, name,))

            return {'ok': True, 'data': {'id': row_id, 'name': name}}
        except sqlite3.IntegrityError:
            return {'ok': False, 'error': 'List already exists'}

    def rename_list(self, user_id: str|int, list_id: str|int, name: str) -> dict:
        query = """
            UPDATE lists SET name=? WHERE user_id=? and id=?
        """
        name = name.strip()
        if not name:
            return {'ok': False, 'error': 'Name cannot be empty'}
        try:
            self.execute_query(query, (name, user_id, list_id,))

            return {'ok': True, 'data': {'id': list_id, 'name': name}}
        except sqlite3.IntegrityError:
            return {'ok': False, 'error': 'Unable to rename the list'}

    def delete_list(self, user_id: str|int, list_id: str|int) -> dict:
        query = """
            DELETE FROM lists WHERE user_id=? and id=?
        """
        try:
            self.execute_query(query, (user_id, list_id,))
            return {'ok': True, 'data': None}
        except Exception:
            return {'ok': False, 'error': 'Unable to delete list'}

    def get_items(self, user_id, list_id: int) -> dict: 
        query = """
            SELECT items.*, lists.name
            FROM items
            JOIN lists ON lists.id = items.list_id
            WHERE lists.user_id=? AND items.list_id=?
        """
        param = (user_id, list_id,)
        lists = self.fetch_all(query, param)
        
        all_lists = []
        try:
            for lists_dict in lists:
                _temp_dict = {'id': lists_dict['id'], 'list_id': lists_dict['name'], 'text': lists_dict['text'], 'is_done': lists_dict['is_done']}
                all_lists.append(_temp_dict)
        except Exception:
            return {'ok': False, 'error': 'An error occured on the server'}

        return {'ok': True, 'data': all_lists}
    
    def create_item(self, user_id: int, list_id: int, text: str) -> dict:
        query = """
            INSERT INTO items (list_id, text)
            SELECT id, ?
            FROM lists
            WHERE id=? AND user_id=?
        """
        text = text.strip()
        if not text:
            return {'ok': False, 'error': 'Text cannot be empty'}

        try:
            row_id = self.execute_query(query, (text, list_id, user_id))
            if not row_id:
                return {'ok': False, 'error': 'List not found or does not belong to user'}
            return {'ok': True, 'data': {'id': row_id, 'list_id': list_id, 'text': text, 'is_done': 0}}
        except sqlite3.IntegrityError:
            return {'ok': False, 'error': 'Unable to create item'}

    def toggle_item(self, user_id: int, item_id: int, is_done: bool) -> dict:
        query = """
            UPDATE items
            SET is_done=?
            WHERE id=?
              AND EXISTS (
                  SELECT 1 FROM lists
                  WHERE lists.id=items.list_id AND lists.user_id=?
              )
        """
        try:
            row_id = self.execute_query(query, (is_done, item_id, user_id))

            return {'ok': True, 'data': {'id': row_id, 'is_done': is_done}}
        except sqlite3.IntegrityError:
            return {'ok': False, 'error': 'Unable to update item'}

    def delete_item(self, user_id: int, item_id: int) -> dict:
        query = """
            DELETE FROM items
            WHERE id=?
              AND EXISTS (
                  SELECT 1 FROM lists
                  WHERE lists.id=items.list_id AND lists.user_id=?
              )
        """
        try:
            self.execute_query(query, (item_id, user_id))
            return {'ok': True, 'data': None}
        except Exception:
            return {'ok': False, 'error': 'Unable to delete item'}

def test_database():
    with tempfile.TemporaryDirectory() as temp_dir:
        db = Database(Path(temp_dir) / "test.db")
        db.create_tables()

        first_user = db.create_user("first@example.com", "first-password")
        second_user = db.create_user("second@example.com", "second-password")
        assert first_user["ok"] and first_user["data"]["id"]
        assert second_user["ok"] and second_user["data"]["id"]
        first_user_id = first_user["data"]["id"]
        second_user_id = second_user["data"]["id"]

        assert db.create_user("first@example.com", "another-password")["ok"] is False
        assert db.create_user("  ", "password")["ok"] is False
        assert db.get_user("first@example.com", "first-password") == {
            "ok": True,
            "data": {"id": first_user_id, "email": "first@example.com"},
        }
        assert db.get_user("first@example.com", "wrong-password")["ok"] is False
        assert db.get_user_by_id(first_user_id) == {
            "ok": True,
            "data": {"id": first_user_id, "email": "first@example.com"},
        }
        assert db.get_user_by_id(-1)["ok"] is False

        assert db.get_lists(first_user_id) == {"ok": True, "data": []}
        first_list = db.create_list(first_user_id, "  First list  ")
        second_list = db.create_list(second_user_id, "Second user's list")
        assert first_list["ok"] and first_list["data"]["name"] == "First list"
        assert second_list["ok"]
        first_list_id = first_list["data"]["id"]
        second_list_id = second_list["data"]["id"]
        assert db.create_list(first_user_id, "   ")["ok"] is False
        assert db.get_lists(first_user_id)["data"] == [
            {"id": first_list_id, "name": "First list"}
        ]

        renamed_list = db.rename_list(first_user_id, first_list_id, "Renamed list")
        assert renamed_list["ok"] and renamed_list["data"]["name"] == "Renamed list"
        assert db.rename_list(first_user_id, first_list_id, "   ")["ok"] is False
        assert db.get_lists(first_user_id)["data"] == [
            {"id": first_list_id, "name": "Renamed list"}
        ]

        assert db.get_items(first_user_id, first_list_id) == {
            "ok": True, "data": []
        }
        item = db.create_item(first_user_id, first_list_id, "  First item  ")
        assert item["ok"] and item["data"]["text"] == "First item"
        item_id = item["data"]["id"]
        assert db.create_item(first_user_id, first_list_id, "   ")["ok"] is False
        assert db.create_item(first_user_id, second_list_id, "Unauthorized")["ok"] is False
        assert db.get_items(second_user_id, first_list_id)["data"] == []

        toggled_item = db.toggle_item(first_user_id, item_id, True)
        assert toggled_item["ok"] and toggled_item["data"]["is_done"] is True
        assert db.get_items(first_user_id, first_list_id)["data"] == [
            {
                "id": item_id,
                "list_id": "Renamed list",
                "text": "First item",
                "is_done": 1,
            }
        ]
        db.toggle_item(second_user_id, item_id, False)
        assert db.get_items(first_user_id, first_list_id)["data"][0]["is_done"] == 1

        db.rename_list(second_user_id, first_list_id, "Unauthorized rename")
        assert db.get_lists(first_user_id)["data"][0]["name"] == "Renamed list"
        db.delete_list(second_user_id, first_list_id)
        assert db.get_lists(first_user_id)["data"][0]["id"] == first_list_id

        db.delete_item(second_user_id, item_id)
        assert len(db.get_items(first_user_id, first_list_id)["data"]) == 1
        assert db.delete_item(first_user_id, item_id)["ok"]
        assert db.get_items(first_user_id, first_list_id)["data"] == []

        assert db.create_item(first_user_id, first_list_id, "Cascade item")["ok"]
        assert db.delete_list(first_user_id, first_list_id)["ok"]
        assert db.get_lists(first_user_id)["data"] == []
        assert db.get_items(first_user_id, first_list_id)["data"] == []
        assert db.get_lists(second_user_id)["data"] == [
            {"id": second_list_id, "name": "Second user's list"}
        ]

    return True

if __name__ == "__main__":
    test_database()