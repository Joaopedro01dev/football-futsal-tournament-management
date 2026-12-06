import sqlite3

from ..database import connect_db
from ..repositories.tournaments import create_torneio as insert_torneio
from ..repositories.tournaments import list_torneios as select_torneios


def list_torneios():
    connection = connect_db()
    try:
        return [dict(row) for row in select_torneios(connection)]
    finally:
        connection.close()


def create_torneio(torneio):
    connection = connect_db()
    try:
        row = insert_torneio(connection, torneio)
        connection.commit()
        return dict(row)
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()
