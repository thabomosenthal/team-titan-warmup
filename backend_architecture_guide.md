# Backend Architecture Guide (Embedded SQLite)

This project runs entirely inside Streamlit using Python's built-in `sqlite3` library—no separate Flask, FastAPI, or Starlette server is required.

## 1. Data Flow

    Streamlit UI (src/features/*/*_ui.py)
            │  calls service functions
            ▼
    Service Layer (src/features/*/*_service.py)
            │  validates input, enforces user_id ownership, runs parameterized SQL
            ▼
    Database Connection (src/db/connection.py)
            │  opens SQLite file, enables foreign keys & row dict access
            ▼
    SQLite File (data/todo.db)  ← auto-created by init_db(), ignored by Git

- **UI layer** only calls `*_service.py` functions and never writes SQL.
- **Service layer** always returns a uniform dictionary:
  - Success: `{"ok": True, "data": ...}`
  - Failure: `{"ok": False, "error": "User-friendly message"}`
- **`data/todo.db`** is created automatically on first run by `init_db()` and listed in `.gitignore` to avoid binary merge conflicts.

---

## 2. Database Schema (`src/db/connection.py`)

Foreign keys are enabled on every connection (`PRAGMA foreign_keys = ON;`) so cascade deletes work automatically.

### `users`
| Column | Type | Notes |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key, auto-increment |
| `email` | `TEXT` | Unique, not null (stored lowercased) |
| `password_hash` | `TEXT` | Not null (`salt$scrypt_hex`) |
| `created_at` | `TIMESTAMP` | Defaults to current timestamp |

### `lists`
| Column | Type | Notes |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key, auto-increment |
| `user_id` | `INTEGER` | Foreign key → `users.id` (`ON DELETE CASCADE`) |
| `name` | `TEXT` | Not null |
| `created_at` | `TIMESTAMP` | Defaults to current timestamp |

### `items`
| Column | Type | Notes |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key, auto-increment |
| `list_id` | `INTEGER` | Foreign key → `lists.id` (`ON DELETE CASCADE`) |
| `text` | `TEXT` | Not null |
| `is_done` | `INTEGER` | `0` (incomplete) or `1` (done), default `0` |
| `created_at` | `TIMESTAMP` | Defaults to current timestamp |

---

## 3. Core Security & SQL Rules

1. **Parameterized queries (`?` placeholders):** Never use f-strings or string concatenation in SQL. Pass values as a tuple to `conn.execute(sql, (val1, val2))` in left-to-right order.
2. **Strict `user_id` isolation:** Even though `items` only stores `list_id`, every function in `item_service.py` requires `user_id` and verifies list ownership via a `JOIN` or subquery (`WHERE id = ? AND list_id IN (SELECT id FROM lists WHERE user_id = ?)`).
3. **Password hashing:** Passwords are salted and hashed with `hashlib.scrypt` and verified with `hmac.compare_digest` (constant-time comparison).
4. **Error handling:** Database calls are wrapped in `try/except sqlite3.Error` so raw tracebacks or SQL details are never returned to the UI.

---

## 4. Service Functions Reference

### `src/db/connection.py`
- **`get_db_path() -> Path`** — Reads `DATABASE_PATH` env var (defaults to `data/todo.db`) and creates the parent directory if missing.
- **`get_connection() -> sqlite3.Connection`** — Opens SQLite with `row_factory = sqlite3.Row` and `PRAGMA foreign_keys = ON;`.
- **`init_db() -> None`** — Creates `users`, `lists`, and `items` tables if they do not already exist.

### `src/features/auth/auth_service.py`
- **`register_user(email: str, password: str) -> dict`**
  - Inserts a new row into `users` with a salted `scrypt` password hash.
  - Handles duplicate emails via `sqlite3.IntegrityError`.
  - Returns `{"ok": True, "data": {"id": ..., "email": ...}}`.
- **`login_user(email: str, password: str) -> dict`**
  - Fetches `id, email, password_hash` by lowercased `email` and verifies password with `hmac.compare_digest`.
  - Returns `{"ok": True, "data": {"id": ..., "email": ...}}`.
- **`get_user_by_id(user_id: int) -> dict`**
  - Fetches `id, email` by `id`.

### `src/features/lists/list_service.py`
- **`get_lists(user_id: int) -> dict`** — `SELECT id, name FROM lists WHERE user_id = ? ORDER BY id ASC`.
- **`create_list(user_id: int, name: str) -> dict`** — `INSERT INTO lists (user_id, name) VALUES (?, ?)`.
- **`rename_list(user_id: int, list_id: int, name: str) -> dict`** — `UPDATE lists SET name = ? WHERE id = ? AND user_id = ?`. Returns error if `rowcount == 0`.
- **`delete_list(user_id: int, list_id: int) -> dict`** — `DELETE FROM lists WHERE id = ? AND user_id = ?`. Cascades deletion to its `items`.

### `src/features/items/item_service.py`
- **`get_items(user_id: int, list_id: int) -> dict`**
  - Uses `JOIN lists l ON i.list_id = l.id WHERE i.list_id = ? AND l.user_id = ?`.
  - Converts SQLite `is_done` (`0`/`1`) to Python `bool`.
- **`create_item(user_id: int, list_id: int, text: str) -> dict`**
  - Verifies `SELECT id FROM lists WHERE id = ? AND user_id = ?` before inserting into `items`.
- **`toggle_item(user_id: int, item_id: int, is_done: bool) -> dict`**
  - Updates `is_done` using `WHERE id = ? AND list_id IN (SELECT id FROM lists WHERE user_id = ?)`.
- **`delete_item(user_id: int, item_id: int) -> dict`**
  - Deletes using `WHERE id = ? AND list_id IN (SELECT id FROM lists WHERE user_id = ?)`.