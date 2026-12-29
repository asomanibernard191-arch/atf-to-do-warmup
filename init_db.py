import os
import sqlite3
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("TODO_DB_PATH", os.path.join(BASE_DIR, "todo.db"))

DEMO_EMAIL = os.getenv("DEMO_EMAIL", "reviewer@atf-demo.local")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "ChangeMe123!")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                list_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                is_done INTEGER NOT NULL DEFAULT 0 CHECK (is_done IN (0, 1)),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (list_id) REFERENCES lists (id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            """
        )

        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            (DEMO_EMAIL,),
        ).fetchone()

        if existing is None:
            password_hash = generate_password_hash(DEMO_PASSWORD)
            cursor = conn.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                (DEMO_EMAIL, password_hash),
            )
            user_id = cursor.lastrowid

            list_cursor = conn.execute(
                "INSERT INTO lists (user_id, title) VALUES (?, ?)",
                (user_id, "Warmup Checklist"),
            )
            list_id = list_cursor.lastrowid

            conn.executemany(
                """
                INSERT INTO todos (list_id, user_id, title, is_done)
                VALUES (?, ?, ?, ?)
                """,
                [
                    (list_id, user_id, "Verify login & session isolation", 1),
                    (list_id, user_id, "Deploy live HTTPS link before deadline", 0),
                ],
            )
            print(f"Seeded demo account: {DEMO_EMAIL} / {DEMO_PASSWORD}")
        else:
            print("Demo account already exists; skipped seeding.")

        conn.commit()
    finally:
        conn.close()

    print(f"Database ready at: {DB_PATH}")


if __name__ == "__main__":
    init_db()