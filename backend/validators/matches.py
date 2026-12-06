from .common import parse_payload_datetime


def _validate_non_negative_integer(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"O campo {name} deve ser um inteiro maior ou igual a zero.")


def validate_partida_payload(payload):
    allowed_fields = {
        "id_torneio",
        "rodada",
        "data_partida",
        "id_equipe_mandante",
        "id_equipe_visitante",
        "gols_mandante",
        "gols_visitante",
        "status",
    }
    unknown_fields = set(payload) - allowed_fields
    if unknown_fields:
        raise ValueError(f"Campo não permitido: {', '.join(sorted(unknown_fields))}.")

    integer_fields = ("id_torneio", "rodada", "id_equipe_mandante", "id_equipe_visitante")
    for field in integer_fields:
        value = payload.get(field)
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"O campo {field} deve ser um inteiro positivo.")

    if payload["id_equipe_mandante"] == payload["id_equipe_visitante"]:
        raise ValueError("A equipe mandante e a visitante devem ser diferentes.")

    gols_mandante = payload.get("gols_mandante")
    gols_visitante = payload.get("gols_visitante")
    if gols_mandante is not None:
        _validate_non_negative_integer(gols_mandante, "gols_mandante")
    if gols_visitante is not None:
        _validate_non_negative_integer(gols_visitante, "gols_visitante")
    if (gols_mandante is None) != (gols_visitante is None):
        raise ValueError("Informe os dois placares ou deixe ambos nulos.")

    status = payload.get("status", "agendada")
    if not isinstance(status, str) or status not in {"agendada", "finalizada"}:
        raise ValueError("O status deve ser agendada ou finalizada.")
    if status == "finalizada" and gols_mandante is None:
        raise ValueError("Uma partida finalizada precisa ter os dois placares.")
    if status == "agendada" and gols_mandante is not None:
        raise ValueError("Uma partida agendada não pode ter placar informado.")

    return {
        "id_torneio": payload["id_torneio"],
        "rodada": payload["rodada"],
        "data_partida": parse_payload_datetime(payload.get("data_partida"), "data_partida"),
        "id_equipe_mandante": payload["id_equipe_mandante"],
        "id_equipe_visitante": payload["id_equipe_visitante"],
        "gols_mandante": gols_mandante,
        "gols_visitante": gols_visitante,
        "status": status,
    }


def validate_resultado_payload(payload):
    allowed_fields = {"gols_mandante", "gols_visitante"}
    unknown_fields = set(payload) - allowed_fields
    if unknown_fields:
        raise ValueError(f"Campo não permitido: {', '.join(sorted(unknown_fields))}.")

    for field in allowed_fields:
        if field not in payload:
            raise ValueError(f"O campo {field} é obrigatório.")
        _validate_non_negative_integer(payload[field], field)
    return {
        "gols_mandante": payload["gols_mandante"],
        "gols_visitante": payload["gols_visitante"],
    }
