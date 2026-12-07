from ..config import PROJECT_ROOT


def get_swagger_ui(handler):
    try:
        content = (PROJECT_ROOT / "swagger.html").read_bytes()
    except OSError:
        handler.log_error("Falha ao carregar a página Swagger UI.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível carregar a documentação.")
        return
    handler.send_bytes(200, "text/html; charset=utf-8", content)


def get_openapi_spec(handler):
    try:
        content = (PROJECT_ROOT / "openapi.yaml").read_bytes()
    except OSError:
        handler.log_error("Falha ao carregar a especificação OpenAPI.")
        handler.send_error_json(500, "INTERNAL_ERROR", "Não foi possível carregar a especificação.")
        return
    handler.send_bytes(200, "application/yaml; charset=utf-8", content)
