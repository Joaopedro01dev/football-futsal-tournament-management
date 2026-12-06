import sqlite3

from ..services.health import check_database


def get(handler):
    try:
        check_database()
    except sqlite3.Error:
        handler.send_error_json(
            503,
            "DATABASE_UNAVAILABLE",
            "Não foi possível acessar o banco de dados.",
        )
        return
    handler.send_json(200, {"data": {"status": "ok", "database": "connected"}})
