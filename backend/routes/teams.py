import sqlite3
from urllib.parse import parse_qs

from ..errors import ResourceConflictError, ResourceNotFoundError
from ..services.teams import (
    create_equipe,
    inscrever_equipe,
    list_equipes,
    list_equipes_do_torneio,
    remover_equipe_do_torneio,
)
from ..validators.common import parse_integer_filter, parse_path_id
from ..validators.teams import (
    validate_equipe_payload,
    validate_torneio_equipe_payload,
)


def is_torneio_equipes_path(path):
    parts = path.strip("/").split("/")
    return len(parts) == 4 and parts[:2] == ["api", "torneios"] and parts[3] == "equipes"


def is_torneio_equipe_item_path(path):
    parts = path.strip("/").split("/")
    return len(parts) == 5 and parts[:2] == ["api", "torneios"] and parts[3] == "equipes"


def get_all(handler, query_string):
    try:
        filters = parse_qs(query_string, keep_blank_values=True)
        id_torneio = parse_integer_filter(filters, "id_torneio")
        equipes = list_equipes(id_torneio)
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao listar equipes.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar as equipes.")
        return
    handler.send_json(200, {"data": equipes})


def get_by_torneio(handler, path):
    raw_id_torneio = path.strip("/").split("/")[2]
    try:
        id_torneio = parse_path_id(raw_id_torneio, "id_torneio")
        equipes = list_equipes_do_torneio(id_torneio)
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return
    except ResourceNotFoundError as error:
        handler.send_error_json(404, "NOT_FOUND", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao listar equipes do torneio.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar as equipes.")
        return
    handler.send_json(200, {"data": equipes})


def create(handler):
    try:
        equipe = validate_equipe_payload(handler.read_json_body())
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        created_equipe = create_equipe(equipe)
    except sqlite3.Error:
        handler.log_error("Falha ao cadastrar equipe.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível cadastrar a equipe.")
        return
    handler.send_json(201, {"data": created_equipe})


def enroll(handler, path):
    raw_id_torneio = path.strip("/").split("/")[2]
    try:
        id_torneio = parse_path_id(raw_id_torneio, "id_torneio")
        payload = validate_torneio_equipe_payload(handler.read_json_body())
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        membership = inscrever_equipe(id_torneio, payload["id_equipe"])
    except ResourceNotFoundError as error:
        handler.send_error_json(404, "NOT_FOUND", str(error))
        return
    except ResourceConflictError as error:
        handler.send_error_json(409, "CONFLICT", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao inscrever equipe no torneio.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível inscrever a equipe.")
        return
    handler.send_json(201, {"data": membership})


def remove_from_torneio(handler, path):
    parts = path.strip("/").split("/")
    try:
        id_torneio = parse_path_id(parts[2], "id_torneio")
        id_equipe = parse_path_id(parts[4], "id_equipe")
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        remover_equipe_do_torneio(id_torneio, id_equipe)
    except ResourceNotFoundError as error:
        handler.send_error_json(404, "NOT_FOUND", str(error))
        return
    except ResourceConflictError as error:
        handler.send_error_json(409, "CONFLICT", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao remover equipe do torneio.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível remover a equipe.")
        return
    handler.send_empty(204)
