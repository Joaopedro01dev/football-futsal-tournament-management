from datetime import date, datetime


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


def parse_payload_date(value, name):
    if value is None:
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


def parse_payload_datetime(value, name):
    if value is None:
        return None
    if not isinstance(value, str) or "T" not in value:
        raise ValueError(f"O campo {name} deve usar uma data e hora RFC 3339 com fuso horário.")
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as error:
        raise ValueError(f"O campo {name} deve usar uma data e hora RFC 3339 com fuso horário.") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"O campo {name} deve incluir um fuso horário RFC 3339.")
    return parsed.isoformat()
