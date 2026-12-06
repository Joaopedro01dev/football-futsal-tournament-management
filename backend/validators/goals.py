def validate_gol_payload(payload):
    allowed_fields = {"id_partida", "id_jogador", "minuto"}
    unknown_fields = set(payload) - allowed_fields
    if unknown_fields:
        raise ValueError(f"Campo não permitido: {', '.join(sorted(unknown_fields))}.")

    for field in ("id_partida", "id_jogador"):
        value = payload.get(field)
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"O campo {field} deve ser um número inteiro positivo.")

    minuto = payload.get("minuto")
    if minuto is not None and (
        isinstance(minuto, bool) or not isinstance(minuto, int) or minuto < 0
    ):
        raise ValueError("O campo minuto deve ser um inteiro maior ou igual a zero ou null.")

    return {
        "id_partida": payload["id_partida"],
        "id_jogador": payload["id_jogador"],
        "minuto": minuto,
    }
