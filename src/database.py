import sqlite3
from pathlib import Path
DB_PATH = Path(__file__).resolve().parent.parent / "database" / "bookstore.db"
INIT_SQL = Path(__file__).resolve().parent.parent / "database" / "init.sql"

def get_connection():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    r = c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='books'").fetchone()
    if r is None and INIT_SQL.exists():
        c.executescript(INIT_SQL.read_text(encoding="utf-8"))
        c.commit()
    c.close()
