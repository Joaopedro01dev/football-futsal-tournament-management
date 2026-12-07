import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit

from .routes import dispatch_delete, dispatch_get, dispatch_patch, dispatch_post


class APIHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_bytes(status, "application/json; charset=utf-8", body)

    def send_bytes(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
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
        dispatch_get(self, urlsplit(self.path))

    def do_POST(self):
        dispatch_post(self, urlsplit(self.path))

    def do_DELETE(self):
        dispatch_delete(self, urlsplit(self.path))

    def do_PATCH(self):
        dispatch_patch(self, urlsplit(self.path))

    def log_message(self, format_string, *args):
        super().log_message(format_string, *args)
