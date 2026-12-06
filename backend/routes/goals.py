import sqlite3
from urllib.parse import parse_qs

from ..errors import ResourceConflictError
from ..services.goals import create_gol, list_gols
from ..validators.common import parse_integer_filter
from ..validators.goals import validate_gol_payload


def get_all(handler, query_string):
    try:
        filters = parse_qs(query_string, keep_blank_values=True)
        id_partida = parse_integer_filter(filters, "id_partida")
        id_jogador = parse_integer_filter(filters, "id_jogador")
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        gols = list_gols(id_partida, id_jogador)
    except sqlite3.Error:
        handler.log_error("Falha ao listar gols.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar os gols.")
        return
    handler.send_json(200, {"data": gols})


def create(handler):
    try:
        gol = validate_gol_payload(handler.read_json_body())
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        created_gol = create_gol(gol)
    except ResourceConflictError as error:
        handler.send_error_json(409, "CONFLICT", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao registrar gol.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível registrar o gol.")
        return
    handler.send_json(201, {"data": created_gol})
