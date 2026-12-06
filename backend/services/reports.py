from ..database import connect_db
from ..repositories.reports import get_artilharia, get_partidas_report as select_partidas_report


def get_artilharia_report(id_torneio, id_equipe=None):
    connection = connect_db()
    try:
        rows = get_artilharia(connection, id_torneio, id_equipe)
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_partidas_report(
    id_torneio,
    rodada=None,
    id_equipe=None,
    data_inicio=None,
    data_fim=None,
):
    connection = connect_db()
    try:
        rows = select_partidas_report(
            connection,
            id_torneio,
            rodada,
            id_equipe,
            data_inicio,
            data_fim,
        )
        return [dict(row) for row in rows]
    finally:
        connection.close()
