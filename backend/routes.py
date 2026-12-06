import json
import sqlite3
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit

from . import services
from .validators import (
    parse_date_filter,
    parse_integer_filter,
    parse_path_id,
    validate_equipe_payload,
    validate_torneio_equipe_payload,
    validate_torneio_payload,
)


class APIHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, status, code, message):
        self.send_json(status, {"error": {"code": code, "message": message}})

    def send_empty(self, status):
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def read_json_body(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length <= 0:
            raise ValueError("O corpo JSON é obrigatório.")
        if content_length > 1_000_000:
            raise ValueError("O corpo da requisição excede o limite permitido.")

        raw_body = self.rfile.read(content_length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ValueError("O corpo deve conter JSON válido em UTF-8.") from error

        if not isinstance(payload, dict):
            raise ValueError("O corpo JSON deve ser um objeto.")
        return payload

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        request = urlsplit(self.path)
        routes = {
            "/api/health": self.get_health,
            "/api/torneios": self.get_torneios,
        }
        if request.path in routes:
            routes[request.path]()
        elif request.path == "/api/equipes":
            self.get_equipes(request.query)
        elif request.path == "/api/relatorios/artilharia":
            self.get_artilharia_report(request.query)
        elif request.path == "/api/relatorios/partidas":
            self.get_partidas_report(request.query)
        elif is_torneio_equipes_path(request.path):
            self.get_equipes_do_torneio(request.path.split("/")[3])
        else:
            self.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")

    def do_POST(self):
        path = urlsplit(self.path).path
        if path == "/api/torneios":
            self.post_torneio()
            return
        if path == "/api/equipes":
            self.post_equipe()
            return
        if is_torneio_equipes_path(path):
            self.post_inscrever_equipe(path.split("/")[3])
            return
        self.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")

    def do_DELETE(self):
        path = urlsplit(self.path).path
        parts = path.strip("/").split("/")
        if len(parts) == 5 and parts[:2] == ["api", "torneios"] and parts[3] == "equipes":
            self.delete_equipe_do_torneio(parts[2], parts[4])
            return
        self.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")

    def get_health(self):
        try:
            services.check_database()
        except sqlite3.Error:
            self.send_error_json(
                503,
                "DATABASE_UNAVAILABLE",
                "Não foi possível acessar o banco de dados.",
            )
            return
        self.send_json(200, {"data": {"status": "ok", "database": "connected"}})

    def get_torneios(self):
        try:
            torneios = services.list_torneios()
        except sqlite3.Error:
            self.log_error("Falha ao listar torneios.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar os torneios.")
            return
        self.send_json(200, {"data": torneios})

    def post_torneio(self):
        try:
            torneio = validate_torneio_payload(self.read_json_body())
        except ValueError as error:
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return

        try:
            created_torneio = services.create_torneio(torneio)
        except sqlite3.Error:
            self.log_error("Falha ao cadastrar torneio.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível cadastrar o torneio.")
            return
        self.send_json(201, {"data": created_torneio})

    def get_equipes(self, query_string):
        try:
            filters = parse_qs(query_string, keep_blank_values=True)
            id_torneio = parse_integer_filter(filters, "id_torneio")
            equipes = services.list_equipes(id_torneio)
        except ValueError as error:
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return
        except sqlite3.Error:
            self.log_error("Falha ao listar equipes.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar as equipes.")
            return
        self.send_json(200, {"data": equipes})

    def get_equipes_do_torneio(self, raw_id_torneio):
        try:
            id_torneio = parse_path_id(raw_id_torneio, "id_torneio")
            equipes = services.list_equipes_do_torneio(id_torneio)
        except ValueError as error:
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return
        except services.ResourceNotFoundError as error:
            self.send_error_json(404, "NOT_FOUND", str(error))
            return
        except sqlite3.Error:
            self.log_error("Falha ao listar equipes do torneio.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível listar as equipes.")
            return
        self.send_json(200, {"data": equipes})

    def post_equipe(self):
        try:
            equipe = validate_equipe_payload(self.read_json_body())
        except ValueError as error:
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return

        try:
            created_equipe = services.create_equipe(equipe)
        except sqlite3.Error:
            self.log_error("Falha ao cadastrar equipe.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível cadastrar a equipe.")
            return
        self.send_json(201, {"data": created_equipe})

    def post_inscrever_equipe(self, raw_id_torneio):
        try:
            id_torneio = parse_path_id(raw_id_torneio, "id_torneio")
            payload = validate_torneio_equipe_payload(self.read_json_body())
        except ValueError as error:
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return

        try:
            membership = services.inscrever_equipe(id_torneio, payload["id_equipe"])
        except services.ResourceNotFoundError as error:
            self.send_error_json(404, "NOT_FOUND", str(error))
            return
        except services.ResourceConflictError as error:
            self.send_error_json(409, "CONFLICT", str(error))
            return
        except sqlite3.Error:
            self.log_error("Falha ao inscrever equipe no torneio.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível inscrever a equipe.")
            return
        self.send_json(201, {"data": membership})

    def delete_equipe_do_torneio(self, raw_id_torneio, raw_id_equipe):
        try:
            id_torneio = parse_path_id(raw_id_torneio, "id_torneio")
            id_equipe = parse_path_id(raw_id_equipe, "id_equipe")
        except ValueError as error:
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return

        try:
            services.remover_equipe_do_torneio(id_torneio, id_equipe)
        except services.ResourceNotFoundError as error:
            self.send_error_json(404, "NOT_FOUND", str(error))
            return
        except services.ResourceConflictError as error:
            self.send_error_json(409, "CONFLICT", str(error))
            return
        except sqlite3.Error:
            self.log_error("Falha ao remover equipe do torneio.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível remover a equipe.")
            return
        self.send_empty(204)

    def get_artilharia_report(self, query_string):
        try:
            filters = parse_qs(query_string, keep_blank_values=True)
            id_torneio = parse_integer_filter(filters, "id_torneio", required=True)
            id_equipe = parse_integer_filter(filters, "id_equipe")
        except ValueError as error:
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return

        try:
            rows = services.get_artilharia_report(id_torneio, id_equipe)
        except sqlite3.Error:
            self.log_error("Falha ao consultar o relatório de artilharia.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível gerar o relatório.")
            return
        self.send_json(200, {"data": rows})

    def get_partidas_report(self, query_string):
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
            self.send_error_json(400, "INVALID_INPUT", str(error))
            return

        try:
            rows = services.get_partidas_report(
                id_torneio,
                rodada,
                id_equipe,
                data_inicio,
                data_fim,
            )
        except sqlite3.Error:
            self.log_error("Falha ao consultar o relatório de partidas.")
            self.send_error_json(500, "INTERNAL_ERROR", "Não foi possível gerar o relatório.")
            return
        self.send_json(200, {"data": rows})

    def do_PATCH(self):
        self.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")

    def log_message(self, format_string, *args):
        super().log_message(format_string, *args)


def is_torneio_equipes_path(path):
    parts = path.strip("/").split("/")
    return len(parts) == 4 and parts[:2] == ["api", "torneios"] and parts[3] == "equipes"
