
import sqlite3
from datetime import datetime, timezone


class AfterlightMemory:

    def __init__(self, database="afterlight_memory.db"):
        self.database = database
        self.initialize()

    def connect(self):
        return sqlite3.connect(self.database)

    def initialize(self):
        with self.connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def save(self, user_id, content):
        content = content.strip()

        if not content:
            return False

        with self.connect() as db:
            db.execute(
                """
                INSERT INTO memories (user_id, content, created_at)
                VALUES (?, ?, ?)
                """,
                (
                    str(user_id),
                    content,
                    datetime.now(timezone.utc).isoformat()
                )
            )

        return True

    def get_all(self, user_id):
        with self.connect() as db:
            rows = db.execute(
                """
                SELECT id, content, created_at
                FROM memories
                WHERE user_id = ?
                ORDER BY id DESC
                """,
                (str(user_id),)
            ).fetchall()

        return rows

    def forget_all(self, user_id):
        with self.connect() as db:
            db.execute(
                "DELETE FROM memories WHERE user_id = ?",
                (str(user_id),)
            )

        return True
