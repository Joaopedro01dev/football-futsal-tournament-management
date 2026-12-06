def validate_jogador_payload(payload):
    allowed_fields = {"id_equipe", "nome", "numero_camisa"}
    unknown_fields = set(payload) - allowed_fields
    if unknown_fields:
        raise ValueError(f"Campo não permitido: {', '.join(sorted(unknown_fields))}.")

    id_equipe = payload.get("id_equipe")
    if isinstance(id_equipe, bool) or not isinstance(id_equipe, int) or id_equipe < 1:
        raise ValueError("O campo id_equipe deve ser um número inteiro positivo.")

    nome = payload.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("O campo nome é obrigatório.")
    nome = nome.strip()
    if len(nome) > 100:
        raise ValueError("O campo nome deve ter no máximo 100 caracteres.")

    numero_camisa = payload.get("numero_camisa")
    if numero_camisa is not None:
        if (
            isinstance(numero_camisa, bool)
            or not isinstance(numero_camisa, int)
            or not 1 <= numero_camisa <= 99
        ):
            raise ValueError("numero_camisa deve ser um inteiro entre 1 e 99 ou null.")

    return {
        "id_equipe": id_equipe,
        "nome": nome,
        "numero_camisa": numero_camisa,
    }
