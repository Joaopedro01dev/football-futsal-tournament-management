import sqlite3
from urllib.parse import parse_qs

from ..errors import ResourceConflictError, ResourceNotFoundError
from ..services.matches import create_partida, list_partidas, update_resultado_partida
from ..validators.common import parse_date_filter, parse_integer_filter, parse_path_id
from ..validators.matches import validate_partida_payload, validate_resultado_payload


def is_resultado_path(path):
    parts = path.strip("/").split("/")
    return len(parts) == 4 and parts[:2] == ["api", "partidas"] and parts[3] == "resultado"


def get_all(handler, query_string):
    try:
        filters = parse_qs(query_string, keep_blank_values=True)
        id_torneio = parse_integer_filter(filters, "id_torneio")
        rodada = parse_integer_filter(filters, "rodada")
        id_equipe = parse_integer_filter(filters, "id_equipe")
        data_inicio = parse_date_filter(filters, "data_inicio")
        data_fim = parse_date_filter(filters, "data_fim")
        if data_inicio and data_fim and data_inicio > data_fim:
            raise ValueError("data_inicio não pode ser posterior a data_fim.")
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        partidas = list_partidas(id_torneio, rodada, id_equipe, data_inicio, data_fim)
    except sqlite3.Error:
        handler.log_error("Falha ao listar partidas.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar as partidas.")
        return
    handler.send_json(200, {"data": partidas})


def create(handler):
    try:
        partida = validate_partida_payload(handler.read_json_body())
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        created_partida = create_partida(partida)
    except ResourceConflictError as error:
        handler.send_error_json(409, "CONFLICT", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao cadastrar partida.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível cadastrar a partida.")
        return
    handler.send_json(201, {"data": created_partida})


def update_resultado(handler, path):
    raw_id_partida = path.strip("/").split("/")[2]
    try:
        id_partida = parse_path_id(raw_id_partida, "id_partida")
        resultado = validate_resultado_payload(handler.read_json_body())
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        partida = update_resultado_partida(id_partida, resultado)
    except ResourceNotFoundError as error:
        handler.send_error_json(404, "NOT_FOUND", str(error))
        return
    except sqlite3.Error:
        handler.log_error("Falha ao atualizar resultado da partida.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível atualizar o resultado.")
        return
    handler.send_json(200, {"data": partida})
