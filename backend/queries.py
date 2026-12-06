def list_torneios(connection):
    sql = """
        SELECT
            id_torneio,
            nome,
            modalidade,
            data_inicio,
            data_fim,
            status
        FROM torneio
        ORDER BY nome COLLATE NOCASE ASC, id_torneio ASC
    """
    return connection.execute(sql).fetchall()


def create_torneio(connection, torneio):
    sql = """
        INSERT INTO torneio (
            nome,
            modalidade,
            data_inicio,
            data_fim,
            status
        )
        VALUES (?, ?, ?, ?, ?)
    """
    cursor = connection.execute(
        sql,
        (
            torneio["nome"],
            torneio["modalidade"],
            torneio["data_inicio"],
            torneio["data_fim"],
            torneio["status"],
        ),
    )
    id_torneio = cursor.lastrowid
    return connection.execute(
        """
        SELECT id_torneio, nome, modalidade, data_inicio, data_fim, status
        FROM torneio
        WHERE id_torneio = ?
        """,
        (id_torneio,),
    ).fetchone()


def list_equipes(connection, id_torneio=None):
    sql = """
        SELECT
            equipe.id_equipe,
            equipe.nome,
            torneio_equipe.id_torneio
        FROM equipe
        LEFT JOIN torneio_equipe
            ON torneio_equipe.id_equipe = equipe.id_equipe
        WHERE (
            ? IS NULL
            OR EXISTS (
                SELECT 1
                FROM torneio_equipe AS filtro
                WHERE filtro.id_equipe = equipe.id_equipe
                  AND filtro.id_torneio = ?
            )
        )
        ORDER BY equipe.nome COLLATE NOCASE ASC, equipe.id_equipe ASC
    """
    return connection.execute(sql, (id_torneio, id_torneio)).fetchall()


def torneio_exists(connection, id_torneio):
    return connection.execute(
        "SELECT 1 FROM torneio WHERE id_torneio = ?",
        (id_torneio,),
    ).fetchone() is not None


def equipe_exists(connection, id_equipe):
    return connection.execute(
        "SELECT 1 FROM equipe WHERE id_equipe = ?",
        (id_equipe,),
    ).fetchone() is not None


def create_equipe(connection, nome):
    cursor = connection.execute(
        "INSERT INTO equipe (nome) VALUES (?)",
        (nome,),
    )
    return connection.execute(
        "SELECT id_equipe, nome FROM equipe WHERE id_equipe = ?",
        (cursor.lastrowid,),
    ).fetchone()


def torneio_equipe_exists(connection, id_torneio, id_equipe):
    return connection.execute(
        """
        SELECT 1
        FROM torneio_equipe
        WHERE id_torneio = ? AND id_equipe = ?
        """,
        (id_torneio, id_equipe),
    ).fetchone() is not None


def create_torneio_equipe(connection, id_torneio, id_equipe):
    connection.execute(
        """
        INSERT INTO torneio_equipe (id_torneio, id_equipe)
        VALUES (?, ?)
        """,
        (id_torneio, id_equipe),
    )
    return connection.execute(
        """
        SELECT
            torneio_equipe.id_torneio,
            torneio_equipe.id_equipe,
            equipe.nome AS nome_equipe
        FROM torneio_equipe
        INNER JOIN equipe
            ON equipe.id_equipe = torneio_equipe.id_equipe
        WHERE torneio_equipe.id_torneio = ?
          AND torneio_equipe.id_equipe = ?
        """,
        (id_torneio, id_equipe),
    ).fetchone()


def equipe_tem_partidas(connection, id_torneio, id_equipe):
    return connection.execute(
        """
        SELECT 1
        FROM partida
        WHERE id_torneio = ?
          AND (id_equipe_mandante = ? OR id_equipe_visitante = ?)
        LIMIT 1
        """,
        (id_torneio, id_equipe, id_equipe),
    ).fetchone() is not None


def delete_torneio_equipe(connection, id_torneio, id_equipe):
    cursor = connection.execute(
        """
        DELETE FROM torneio_equipe
        WHERE id_torneio = ? AND id_equipe = ?
        """,
        (id_torneio, id_equipe),
    )
    return cursor.rowcount > 0


def get_artilharia(connection, id_torneio, id_equipe=None):
    sql = """
        SELECT
            jogador.id_jogador,
            jogador.nome AS nome_jogador,
            equipe.id_equipe,
            equipe.nome AS nome_equipe,
            COUNT(partida.id_partida) AS total_gols
        FROM torneio_equipe
        INNER JOIN equipe
            ON equipe.id_equipe = torneio_equipe.id_equipe
        INNER JOIN jogador
            ON jogador.id_equipe = equipe.id_equipe
        LEFT JOIN gol
            ON gol.id_jogador = jogador.id_jogador
        LEFT JOIN partida
            ON partida.id_partida = gol.id_partida
            AND partida.id_torneio = torneio_equipe.id_torneio
        WHERE torneio_equipe.id_torneio = ?
          AND (? IS NULL OR equipe.id_equipe = ?)
        GROUP BY
            jogador.id_jogador,
            jogador.nome,
            equipe.id_equipe,
            equipe.nome
        ORDER BY total_gols DESC, jogador.nome COLLATE NOCASE ASC
    """
    return connection.execute(sql, (id_torneio, id_equipe, id_equipe)).fetchall()


def get_partidas_report(connection, id_torneio, rodada=None, id_equipe=None, data_inicio=None, data_fim=None,):
    sql = """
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
        WHERE partida.id_torneio = ?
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
