import sqlite3

from ..database import connect_db
from ..errors import ResourceConflictError
from ..repositories.goals import (
    create_gol as insert_gol,
    jogador_participa_da_partida,
    list_gols as select_gols,
)
from ..repositories.matches import partida_exists
from ..repositories.players import jogador_exists


def list_gols(id_partida=None, id_jogador=None):
    connection = connect_db()
    try:
        rows = select_gols(connection, id_partida, id_jogador)
        return [dict(row) for row in rows]
    finally:
        connection.close()


def create_gol(gol):
    connection = connect_db()
    try:
        if not partida_exists(connection, gol["id_partida"]):
            raise ResourceConflictError("A partida informada não existe.")
        if not jogador_exists(connection, gol["id_jogador"]):
            raise ResourceConflictError("O jogador informado não existe.")
        if not jogador_participa_da_partida(
            connection,
            gol["id_jogador"],
            gol["id_partida"],
        ):
            raise ResourceConflictError("O jogador precisa pertencer a uma das equipes da partida.")

        row = insert_gol(connection, gol)
        connection.commit()
        return dict(row)
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()
