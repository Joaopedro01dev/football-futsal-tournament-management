def _select_partidas_sql():
    return """
        SELECT
            partida.id_partida,
            partida.id_torneio,
            partida.rodada,
            partida.data_partida,
            partida.id_equipe_mandante,
            equipe_mandante.nome AS nome_equipe_mandante,
            partida.id_equipe_visitante,
            equipe_visitante.nome AS nome_equipe_visitante,
            partida.gols_mandante,
            partida.gols_visitante,
            partida.status
        FROM partida
        INNER JOIN equipe AS equipe_mandante
            ON equipe_mandante.id_equipe = partida.id_equipe_mandante
        INNER JOIN equipe AS equipe_visitante
            ON equipe_visitante.id_equipe = partida.id_equipe_visitante
    """


def list_partidas(
    connection,
    id_torneio=None,
    rodada=None,
    id_equipe=None,
    data_inicio=None,
    data_fim=None,
):
    sql = _select_partidas_sql() + """
        WHERE (? IS NULL OR partida.id_torneio = ?)
          AND (? IS NULL OR partida.rodada = ?)
          AND (
              ? IS NULL
              OR partida.id_equipe_mandante = ?
              OR partida.id_equipe_visitante = ?
          )
          AND (? IS NULL OR date(partida.data_partida) >= date(?))
          AND (? IS NULL OR date(partida.data_partida) <= date(?))
        ORDER BY
            partida.rodada ASC,
            partida.data_partida ASC,
            partida.id_partida ASC
    """
    parameters = (
        id_torneio,
        id_torneio,
        rodada,
        rodada,
        id_equipe,
        id_equipe,
        id_equipe,
        data_inicio,
        data_inicio,
        data_fim,
        data_fim,
    )
    return connection.execute(sql, parameters).fetchall()


def partida_exists(connection, id_partida):
    return connection.execute(
        "SELECT 1 FROM partida WHERE id_partida = ?",
        (id_partida,),
    ).fetchone() is not None


def create_partida(connection, partida):
    cursor = connection.execute(
        """
        INSERT INTO partida (
            id_torneio,
            rodada,
            data_partida,
            id_equipe_mandante,
            id_equipe_visitante,
            gols_mandante,
            gols_visitante,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            partida["id_torneio"],
            partida["rodada"],
            partida["data_partida"],
            partida["id_equipe_mandante"],
            partida["id_equipe_visitante"],
            partida["gols_mandante"],
            partida["gols_visitante"],
            partida["status"],
        ),
    )
    return get_partida(connection, cursor.lastrowid)


def get_partida(connection, id_partida):
    sql = _select_partidas_sql() + " WHERE partida.id_partida = ?"
    return connection.execute(sql, (id_partida,)).fetchone()


def update_partida_resultado(connection, id_partida, gols_mandante, gols_visitante):
    connection.execute(
        """
        UPDATE partida
        SET gols_mandante = ?, gols_visitante = ?, status = 'finalizada'
        WHERE id_partida = ?
        """,
        (gols_mandante, gols_visitante, id_partida),
    )
    return get_partida(connection, id_partida)


def delete_torneio_partidas(connection, id_torneio):
    connection.execute("DELETE FROM partida WHERE id_torneio = ?", (id_torneio,))
