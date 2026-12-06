import sqlite3

from ..database import connect_db
from ..errors import ResourceConflictError, ResourceNotFoundError
from ..repositories.matches import (
    create_partida as insert_partida,
    get_partida,
    list_partidas as select_partidas,
    partida_exists,
    update_partida_resultado as update_resultado,
)
from ..repositories.teams import equipe_exists, torneio_equipe_exists
from ..repositories.tournaments import torneio_exists


def list_partidas(
    id_torneio=None,
    rodada=None,
    id_equipe=None,
    data_inicio=None,
    data_fim=None,
):
    connection = connect_db()
    try:
        rows = select_partidas(
            connection,
            id_torneio,
            rodada,
            id_equipe,
            data_inicio,
            data_fim,
        )
        return [dict(row) for row in rows]
    finally:
        connection.close()


def create_partida(partida):
    connection = connect_db()
    try:
        if not torneio_exists(connection, partida["id_torneio"]):
            raise ResourceConflictError("O torneio informado não existe.")
        for field in ("id_equipe_mandante", "id_equipe_visitante"):
            id_equipe = partida[field]
            if not equipe_exists(connection, id_equipe):
                raise ResourceConflictError("Uma das equipes informadas não existe.")
            if not torneio_equipe_exists(connection, partida["id_torneio"], id_equipe):
                raise ResourceConflictError("As duas equipes precisam estar inscritas no torneio.")

        row = insert_partida(connection, partida)
        connection.commit()
        return dict(row)
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()


def update_resultado_partida(id_partida, resultado):
    connection = connect_db()
    try:
        if not partida_exists(connection, id_partida):
            raise ResourceNotFoundError("Partida não encontrada.")
        row = update_resultado(
            connection,
            id_partida,
            resultado["gols_mandante"],
            resultado["gols_visitante"],
        )
        connection.commit()
        return dict(row)
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()
