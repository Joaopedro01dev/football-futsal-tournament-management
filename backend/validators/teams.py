def validate_equipe_payload(payload):
    unknown_fields = set(payload) - {"nome"}
    if unknown_fields:
        raise ValueError(f"Campo não permitido: {', '.join(sorted(unknown_fields))}.")

    nome = payload.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("O campo nome é obrigatório.")
    nome = nome.strip()
    if len(nome) > 100:
        raise ValueError("O campo nome deve ter no máximo 100 caracteres.")
    return {"nome": nome}


def validate_torneio_equipe_payload(payload):
    unknown_fields = set(payload) - {"id_equipe"}
    if unknown_fields:
        raise ValueError(f"Campo não permitido: {', '.join(sorted(unknown_fields))}.")

    id_equipe = payload.get("id_equipe")
    if isinstance(id_equipe, bool) or not isinstance(id_equipe, int) or id_equipe < 1:
        raise ValueError("O campo id_equipe deve ser um número inteiro positivo.")
    return {"id_equipe": id_equipe}
