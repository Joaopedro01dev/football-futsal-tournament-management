from . import documentation, goals, health, matches, players, reports, teams, tournaments


def dispatch_get(handler, request):
    path = request.path
    if path == "/api/health":
        health.get(handler)
    elif path in {"/docs", "/docs/"}:
        documentation.get_swagger_ui(handler)
    elif path == "/openapi.yaml":
        documentation.get_openapi_spec(handler)
    elif path == "/api/torneios":
        tournaments.get_all(handler)
    elif path == "/api/equipes":
        teams.get_all(handler, request.query)
    elif teams.is_torneio_equipes_path(path):
        teams.get_by_torneio(handler, path)
    elif path == "/api/jogadores":
        players.get_all(handler, request.query)
    elif path == "/api/partidas":
        matches.get_all(handler, request.query)
    elif path == "/api/gols":
        goals.get_all(handler, request.query)
    elif path == "/api/relatorios/artilharia":
        reports.get_artilharia(handler, request.query)
    elif path == "/api/relatorios/partidas":
        reports.get_partidas(handler, request.query)
    else:
        handler.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")


def dispatch_post(handler, request):
    path = request.path
    if path == "/api/torneios":
        tournaments.create(handler)
    elif path == "/api/equipes":
        teams.create(handler)
    elif path == "/api/jogadores":
        players.create(handler)
    elif path == "/api/partidas":
        matches.create(handler)
    elif path == "/api/gols":
        goals.create(handler)
    elif teams.is_torneio_equipes_path(path):
        teams.enroll(handler, path)
    else:
        handler.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")


def dispatch_delete(handler, request):
    if tournaments.is_torneio_item_path(request.path):
        tournaments.delete(handler, request.path)
        return
    if teams.is_torneio_equipe_item_path(request.path):
        teams.remove_from_torneio(handler, request.path)
        return
    handler.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")


def dispatch_patch(handler, request):
    if matches.is_resultado_path(request.path):
        matches.update_resultado(handler, request.path)
        return
    handler.send_error_json(404, "NOT_FOUND", "Rota não encontrada.")
