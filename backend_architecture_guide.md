# Backend Architecture Guide (Embedded SQLite)

This project runs entirely inside Streamlit using Python's built-in `sqlite3` library—no separate Flask, FastAPI, or Starlette server is required.

## 1. Data Flow

    Streamlit UI (src/features/*/*_ui.py)
            │  calls service functions
            ▼
    Service Layer (src/features/*/*_service.py)
            │  validates input, delegates to repository
            ▼
    Repository Layer (src/db/db_repo.py — Database)
            │  enforces user_id ownership, runs parameterized SQL, returns uniform dicts
            ▼
    Database Manager (src/db/database_manager.py — DatabaseManager)
            │  context-managed SQLite connections, WAL mode, foreign keys, module logging
            ▼
    SQLite File (data/todo.db)  ← auto-created by init_db(), ignored by Git

- **UI layer** only calls `*_service.py` functions and never writes SQL.
- **Service layer** provides clean feature-scoped wrappers over `Database`.
- **Repository layer (`db_repo.py`)** always returns a uniform dictionary:
  - Success: `{"ok": True, "data": ...}`
  - Failure: `{"ok": False, "error": "User-friendly message"}`
- **`data/todo.db`** is created automatically on first run by `init_db()` and listed in `.gitignore` (along with `*.db-wal`, `*.db-shm`, and `*.db-journal`) to avoid binary merge conflicts.

---

## 2. Database Schema (`src/db/db_repo.py`)

Foreign keys are enabled on every connection (`PRAGMA foreign_keys = ON;`) alongside `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=NORMAL`, and `PRAGMA busy_timeout=3000`.

### `users`
| Column | Type | Notes |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key, auto-increment |
| `email` | `TEXT` | Unique, not null (stored `.strip().lower()`) |
| `password_hash` | `TEXT` | Not null (`salt$scrypt_hex`) |
| `created_at` | `TIMESTAMP` | Defaults to current timestamp |

### `lists`
| Column | Type | Notes |
| --- | --- | --- |
| `id` | `INTEGER` | Primary key, auto-increment |
| `user_id` | `INTEGER` | Foreign key → `users.id` (`ON DELETE CASCADE`) |
| `name` | `TEXT` | Not null, `UNIQUE(user_id, name)` (unique per user, not globally) |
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

## 3. Core Security, Reliability & SQL Rules

1. **Context-managed connections:** `DatabaseManager._get_connection()` is a `@contextmanager` that commits on success, rolls back on error, and always closes the connection—used via `with self._get_connection() as conn:` across all methods including `stream_rows()`.
2. **Parameterized queries (`?` placeholders):** Never use f-strings or string concatenation in SQL. Pass values as a tuple in left-to-right order.
3. **Strict `user_id` isolation:** Even though `items` only stores `list_id`, every item operation requires `user_id` and verifies list ownership via a `JOIN` or subquery (`WHERE id = ? AND list_id IN (SELECT id FROM lists WHERE user_id = ?)`).
4. **Password hashing:** Passwords are salted and hashed with `hashlib.scrypt` and verified with `hmac.compare_digest` (constant-time comparison).
5. **Email normalization:** Emails are normalized with `.strip().lower()` on signup and login.
6. **Session persistence:** `src/utils/session.py` signs `user_id` with HMAC-SHA256 in the `?session=` query parameter, reading `SESSION_SECRET` from `os.getenv("SESSION_SECRET")` first, then `st.secrets["SESSION_SECRET"]`, with a dev fallback.
7. **Error handling & logging:** Repository calls catch specific `sqlite3.Error` exceptions so raw tracebacks or SQL details are never returned to the UI. `DatabaseManager` uses a module-level logger (`logger = logging.getLogger(__name__)`) instead of the root logger (Ruff `LOG015`, `TRY401`).

---

## 4. Module & Service Reference

### `src/db/database_manager.py` (`DatabaseManager`)
- **`_get_connection()`** — Context manager opening SQLite with `row_factory = sqlite3.Row`, WAL mode, busy timeout, and `foreign_keys = ON`.
- **`execute_script(script: str)`** — Runs multi-statement SQL scripts (table creation).
- **`execute_query(query: str, params: tuple = ()) -> int | None`** — Runs write queries and returns `cursor.lastrowid`.
- **`fetch_one(query: str, params: tuple = ()) -> dict | None`** — Fetches a single row as a dict.
- **`fetch_all(query: str, params: tuple = ()) -> list`** — Fetches all rows as a list of dicts.
- **`stream_rows(query: str, params: tuple = ())`** — Memory-efficient generator yielding rows as dicts using `with self._get_connection() as conn:`.

### `src/db/db_repo.py` (`Database(DatabaseManager)`)
Handles schema initialization and parameterized CRUD queries returning `{"ok": bool, "data" | "error": ...}` for users, lists, and items.

### `src/features/auth/auth_service.py`
- **`register_user(email: str, password: str) -> dict`** — Inserts a new user with a lowercased email and salted `scrypt` hash; handles duplicates via `sqlite3.IntegrityError`.
- **`login_user(email: str, password: str) -> dict`** — Fetches `id, email, password_hash` and verifies password with `hmac.compare_digest`.
- **`get_user_by_id(user_id: int) -> dict`** — Fetches `id, email` by `id`.

### `src/features/lists/list_service.py`
- **`get_lists(user_id: int) -> dict`** — Lists all lists for `user_id` ordered by `id ASC`.
- **`create_list(user_id: int, name: str) -> dict`** — Inserts a list under `UNIQUE(user_id, name)`.
- **`rename_list(user_id: int, list_id: int, name: str) -> dict`** — Updates list name scoped to `user_id`; returns an error if `rowcount == 0`.
- **`delete_list(user_id: int, list_id: int) -> dict`** — Deletes a list scoped to `user_id` and cascades to its `items`.

### `src/features/items/item_service.py`
- **`get_items(user_id: int, list_id: int) -> dict`** — Returns items joined on `lists` for ownership, converting `is_done` (`0`/`1`) to Python `bool`.
- **`create_item(user_id: int, list_id: int, text: str) -> dict`** — Verifies list ownership before inserting into `items`.
- **`toggle_item(user_id: int, item_id: int, is_done: bool) -> dict`** — Updates `is_done` scoped to `user_id`.
- **`update_item_text(user_id: int, item_id: int, text: str) -> dict`** — Updates item `text` scoped to `user_id`.
- **`delete_item(user_id: int, item_id: int) -> dict`** — Deletes an item scoped to `user_id`.
