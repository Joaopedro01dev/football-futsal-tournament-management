import sqlite3
from urllib.parse import parse_qs

from ..services.reports import get_artilharia_report, get_partidas_report
from ..validators.common import parse_date_filter, parse_integer_filter


def get_artilharia(handler, query_string):
    try:
        filters = parse_qs(query_string, keep_blank_values=True)
        id_torneio = parse_integer_filter(filters, "id_torneio", required=True)
        id_equipe = parse_integer_filter(filters, "id_equipe")
    except ValueError as error:
        handler.send_error_json(400, "INVALID_INPUT", str(error))
        return

    try:
        rows = get_artilharia_report(id_torneio, id_equipe)
    except sqlite3.Error:
        handler.log_error("Falha ao consultar o relatório de artilharia.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível gerar o relatório.")
        return
    handler.send_json(200, {"data": rows})


def get_partidas(handler, query_string):
    try:
        filters = parse_qs(query_string, keep_blank_values=True)
        id_torneio = parse_integer_filter(filters, "id_torneio", required=True)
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
        rows = get_partidas_report(
            id_torneio,
            rodada,
            id_equipe,
            data_inicio,
            data_fim,
        )
    except sqlite3.Error:
        handler.log_error("Falha ao consultar o relatório de partidas.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível gerar o relatório.")
        return
    handler.send_json(200, {"data": rows})
