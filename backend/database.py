from pathlib import Path
import sqlite3

if __package__:
    from .config import DATABASE_PATH
else:  
    DATABASE_PATH = Path(__file__).resolve().parent.parent / "database" / "torneio.db"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = PROJECT_ROOT / "database" / "schema.sql"


def initialize_database() -> Path:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)

    return DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    initialize_database()
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def connect_db() -> sqlite3.Connection:
    return get_connection()