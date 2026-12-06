"""Conexão e inicialização local do banco SQLite do torneio."""

from pathlib import Path
import sqlite3


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "database" / "torneio.db"
SCHEMA_PATH = PROJECT_ROOT / "database" / "schema.sql"


def initialize_database() -> Path:
    """Cria o arquivo e aplica o schema idempotente sem apagar os dados."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)

    return DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    """Retorna uma conexão pronta; inicializa o arquivo se ainda não existir."""
    initialize_database()
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection
