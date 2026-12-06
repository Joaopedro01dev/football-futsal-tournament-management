import sqlite3

from .database import connect_db
from .queries import (
    create_equipe as insert_equipe,
    create_torneio as insert_torneio,
    create_torneio_equipe,
    delete_torneio_equipe,
    equipe_exists,
    equipe_tem_partidas,
    get_artilharia,
    get_partidas_report as select_partidas_report,
    list_equipes as select_equipes,
    list_torneios as select_torneios,
    torneio_equipe_exists,
    torneio_exists,
)


class ResourceNotFoundError(Exception):
    pass


class ResourceConflictError(Exception):
    pass


def check_database():
    connection = connect_db()
    try:
        connection.execute("SELECT 1").fetchone()
    finally:
        connection.close()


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


def _format_equipes(rows):
    equipes = {}
    for row in rows:
        id_equipe = row["id_equipe"]
        if id_equipe not in equipes:
            equipes[id_equipe] = {
                "id_equipe": id_equipe,
                "nome": row["nome"],
                "ids_torneios": [],
            }
        id_torneio = row["id_torneio"]
        if id_torneio is not None and id_torneio not in equipes[id_equipe]["ids_torneios"]:
            equipes[id_equipe]["ids_torneios"].append(id_torneio)
    return list(equipes.values())


def list_equipes(id_torneio=None):
    connection = connect_db()
    try:
        rows = select_equipes(connection, id_torneio)
        return _format_equipes(rows)
    finally:
        connection.close()


def list_equipes_do_torneio(id_torneio):
    connection = connect_db()
    try:
        if not torneio_exists(connection, id_torneio):
            raise ResourceNotFoundError("Torneio não encontrado.")
        rows = select_equipes(connection, id_torneio)
        return _format_equipes(rows)
    finally:
        connection.close()


def create_equipe(equipe):
    connection = connect_db()
    try:
        row = insert_equipe(connection, equipe["nome"])
        connection.commit()
        return {
            "id_equipe": row["id_equipe"],
            "nome": row["nome"],
            "ids_torneios": [],
        }
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()


def inscrever_equipe(id_torneio, id_equipe):
    connection = connect_db()
    try:
        if not torneio_exists(connection, id_torneio):
            raise ResourceNotFoundError("Torneio não encontrado.")
        if not equipe_exists(connection, id_equipe):
            raise ResourceNotFoundError("Equipe não encontrada.")
        if torneio_equipe_exists(connection, id_torneio, id_equipe):
            raise ResourceConflictError("Esta equipe já está inscrita no torneio.")

        row = create_torneio_equipe(connection, id_torneio, id_equipe)
        connection.commit()
        return dict(row)
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()


def remover_equipe_do_torneio(id_torneio, id_equipe):
    connection = connect_db()
    try:
        if not torneio_equipe_exists(connection, id_torneio, id_equipe):
            raise ResourceNotFoundError("Inscrição da equipe não encontrada neste torneio.")
        if equipe_tem_partidas(connection, id_torneio, id_equipe):
            raise ResourceConflictError(
                "A equipe possui partidas neste torneio e não pode ser removida."
            )

        delete_torneio_equipe(connection, id_torneio, id_equipe)
        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_artilharia_report(id_torneio, id_equipe=None):
    connection = connect_db()
    try:
        rows = get_artilharia(connection, id_torneio, id_equipe)
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_partidas_report(
    id_torneio,
    rodada=None,
    id_equipe=None,
    data_inicio=None,
    data_fim=None,
):
    connection = connect_db()
    try:
        rows = select_partidas_report(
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
