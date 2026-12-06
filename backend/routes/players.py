import sqlite3
from urllib.parse import parse_qs

from ..services.players import create_jogador, list_jogadores
from ..validators.common import parse_integer_filter
from ..validators.players import validate_jogador_payload


def get_all(handler, query_string):
    try:
        filters = parse_qs(query_string, keep_blank_values=True)
        id_equipe = parse_integer_filter(filters, "id_equipe")
        jogadores = list_jogadores(id_equipe)
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao listar jogadores.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar os jogadores.")
        return
    handler.send_json(200, {"data": jogadores})


def create(handler):
    try:
        jogador = validate_jogador_payload(handler.read_json_body())
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        created_jogador = create_jogador(jogador)
    except ResourceConflictError as error:
        handler.send_error_json(409, "CONFLICT", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao cadastrar jogador.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível cadastrar o jogador.")
        return
    handler.send_json(201, {"data": created_jogador})
