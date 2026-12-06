import sqlite3

from ..database import connect_db
from ..errors import ResourceConflictError
from ..repositories.players import create_jogador as insert_jogador
from ..repositories.players import list_jogadores as select_jogadores
from ..repositories.teams import equipe_exists


def list_jogadores(id_equipe=None):
    connection = connect_db()
    try:
        rows = select_jogadores(connection, id_equipe)
        return [dict(row) for row in rows]
    finally:
        connection.close()


def create_jogador(jogador):
    connection = connect_db()
    try:
        if not equipe_exists(connection, jogador["id_equipe"]):
            raise ResourceConflictError("A equipe informada não existe.")
        row = insert_jogador(connection, jogador)
        connection.commit()
        return dict(row)
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()
