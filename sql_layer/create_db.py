import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "accounting.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def create_database():
    schema = SCHEMA_PATH.read_text(endcoding="utf-8")
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(schema)
    conn.commit()

    table = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ).fetchall()
    print(f"Database created: {DB_PATH}")
    print("Table:", [t[0] for t in table])

    conn.close()


if __name__ == "__main__":
    create_database()
