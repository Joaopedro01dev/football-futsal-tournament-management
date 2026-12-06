import sqlite3

from ..database import connect_db
from ..errors import ResourceNotFoundError
from ..repositories.goals import delete_players_gols, delete_torneio_gols
from ..repositories.matches import delete_torneio_partidas
from ..repositories.players import delete_players_from_orphan_teams
from ..repositories.teams import (
    delete_orphan_teams,
    delete_torneio_team_links,
    get_orphan_team_ids,
)
from ..repositories.tournaments import (
    delete_torneio,
    get_torneio_team_ids,
    torneio_exists,
)


def delete_torneio_with_dependents(id_torneio):
    connection = connect_db()
    try:
        if not torneio_exists(connection, id_torneio):
            raise ResourceNotFoundError("Torneio não encontrado.")

        team_ids = get_torneio_team_ids(connection, id_torneio)

        delete_torneio_gols(connection, id_torneio)
        delete_torneio_partidas(connection, id_torneio)
        delete_torneio_team_links(connection, id_torneio)
        delete_torneio(connection, id_torneio)

        orphan_team_ids = get_orphan_team_ids(connection, team_ids)
        delete_players_gols(connection, orphan_team_ids)
        delete_players_from_orphan_teams(connection, orphan_team_ids)
        delete_orphan_teams(connection, orphan_team_ids)

        connection.commit()
    except sqlite3.Error:
        connection.rollback()
        raise
    finally:
        connection.close()
