from .common import parse_payload_date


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
