# Team Titan — To-Do List Web App (`team-titan-warmup`)

A multi-user to-do list web application built with **Python**, **Streamlit**, and **SQLite**. Users can register an account, create and manage personal task lists, and track _open vs. completed_ items across devices.

---

## Live Deployment

* **Live URL:** [https://team-titan-warmup.streamlit.app/](https://team-titan-warmup.streamlit.app/)
* **Judge Test Account:**
  * **Email / Username:** `judge@example.com`
  * **Password:** `TitanJudge2026!` *(pre-seeded with sample lists and open/completed items)*

---

## Features Built

* **Authentication & Data Isolation:** Sign up, log in, and log out with hashed passwords (`bcrypt`) and session persistence across page refreshes. Signed-out visitors are restricted to the login screen, and all queries are scoped strictly to the authenticated user's ID.
* **Lists Management:** Create, rename, and delete lists (with confirmation), displaying a live count of open items per list.
* **Items Management:** Add, edit, delete, and toggle items between open and completed states (with strikethrough styling and automatic sorting of completed tasks to the bottom).

---

## Tech Stack & Hosting

* **Frontend & App Runtime:** Python, Streamlit
* **Database:** SQLite (`sqlite3` with row-level `user_id` ownership checks)
* **Security:** `bcrypt` password hashing
* **Hosting:** `Streamlit Community Cloud` with persistent storage for the SQLite database

---

## Project Structure

```text
team-titan-warmup/
├── app.py                         # Streamlit entrypoint & session routing
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment variable template
└── src/
    ├── db/
    │   ├── connection.py          # SQLite connection & table initialization
    │   └── seed.py                # Creates the pre-populated judge test account
    ├── features/
    │   ├── auth/                  # Signup, login, password hashing & auth UI
    │   ├── lists/                 # List CRUD services & sidebar UI
    │   └── items/                 # Item CRUD services & main task view UI
    └── utils/
        └── session.py             # Streamlit session state helpers
