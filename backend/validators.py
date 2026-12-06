from datetime import date


def parse_integer_filter(filters, name, required=False):
    values = filters.get(name)
    if not values:
        if required:
            raise ValueError(f"O filtro {name} é obrigatório.")
        return None
    if len(values) != 1:
        raise ValueError(f"O filtro {name} deve aparecer uma única vez.")

    value = values[0].strip()
    if not value:
        if required:
            raise ValueError(f"O filtro {name} é obrigatório.")
        return None

    try:
        parsed = int(value)
    except ValueError as error:
        raise ValueError(f"O filtro {name} deve ser um número inteiro.") from error
    if parsed < 1:
        raise ValueError(f"O filtro {name} deve ser maior que zero.")
    return parsed


def parse_path_id(value, name):
    try:
        parsed = int(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"O parâmetro {name} deve ser um número inteiro positivo.") from error
    if parsed < 1:
        raise ValueError(f"O parâmetro {name} deve ser um número inteiro positivo.")
    return parsed


def parse_date_filter(filters, name):
    values = filters.get(name)
    if not values:
        return None
    if len(values) != 1:
        raise ValueError(f"O filtro {name} deve aparecer uma única vez.")

    value = values[0].strip()
    if not value:
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"O filtro {name} deve usar o formato YYYY-MM-DD.") from error
    if parsed.isoformat() != value:
        raise ValueError(f"O filtro {name} deve usar o formato YYYY-MM-DD.")
    return parsed.isoformat()


def validate_torneio_payload(payload):
    allowed_fields = {"nome", "modalidade", "data_inicio", "data_fim", "status"}
    unknown_fields = set(payload) - allowed_fields
    if unknown_fields:
        raise ValueError(f"Campo não permitido: {', '.join(sorted(unknown_fields))}.")

    nome = payload.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("O campo nome é obrigatório.")
    nome = nome.strip()
    if len(nome) > 100:
        raise ValueError("O campo nome deve ter no máximo 100 caracteres.")

    modalidade = payload.get("modalidade")
    if not isinstance(modalidade, str):
        raise ValueError("O campo modalidade é obrigatório.")
    modalidade = modalidade.strip().lower()
    if modalidade not in {"futebol", "futsal"}:
        raise ValueError("A modalidade deve ser futebol ou futsal.")

    data_inicio = parse_payload_date(payload.get("data_inicio"), "data_inicio")
    data_fim = parse_payload_date(payload.get("data_fim"), "data_fim")
    if data_inicio and data_fim and data_inicio > data_fim:
        raise ValueError("data_inicio não pode ser posterior a data_fim.")

    status = payload.get("status", "planejado")
    if not isinstance(status, str):
        raise ValueError("O campo status deve ser texto.")
    status = status.strip()
    if status not in {"planejado", "em_andamento", "finalizado"}:
        raise ValueError("O status deve ser planejado, em_andamento ou finalizado.")

    return {
        "nome": nome,
        "modalidade": modalidade,
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "status": status,
    }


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


def parse_payload_date(value, name):
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValueError(f"O campo {name} deve usar o formato YYYY-MM-DD.")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"O campo {name} deve usar o formato YYYY-MM-DD.") from error
    if parsed.isoformat() != value:
        raise ValueError(f"O campo {name} deve usar o formato YYYY-MM-DD.")
    return parsed.isoformat()
