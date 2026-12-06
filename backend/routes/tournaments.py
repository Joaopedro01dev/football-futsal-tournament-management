import sqlite3

from ..errors import ResourceNotFoundError
from ..services.tournament_deletion import delete_torneio_with_dependents
from ..services.tournaments import create_torneio, list_torneios
from ..validators.common import parse_path_id
from ..validators.tournaments import validate_torneio_payload


def get_all(handler):
    try:
        torneios = list_torneios()
    except sqlite3.Error:
        handler.log_error("Falha ao listar torneios.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar os torneios.")
        return
    handler.send_json(200, {"data": torneios})


def create(handler):
    try:
        torneio = validate_torneio_payload(handler.read_json_body())
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        created_torneio = create_torneio(torneio)
    except sqlite3.Error:
        handler.log_error("Falha ao cadastrar torneio.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível cadastrar o torneio.")
        return
    handler.send_json(201, {"data": created_torneio})


def is_torneio_item_path(path):
    parts = path.strip("/").split("/")
    return len(parts) == 3 and parts[:2] == ["api", "torneios"]


def delete(handler, path):
    raw_id_torneio = path.strip("/").split("/")[2]
    try:
        id_torneio = parse_path_id(raw_id_torneio, "id_torneio")
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        delete_torneio_with_dependents(id_torneio)
    except ResourceNotFoundError as error:
        handler.send_error_json(404, "NOT_FOUND", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao excluir torneio e seus dependentes.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível excluir o torneio.")
        return
    handler.send_empty(204)
