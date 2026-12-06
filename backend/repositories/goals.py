def list_gols(connection, id_partida=None, id_jogador=None):
    return connection.execute(
        """
        SELECT
            gol.id_gol,
            gol.id_partida,
            gol.id_jogador,
            gol.minuto,
            jogador.nome AS nome_jogador,
            equipe.nome AS nome_equipe
        FROM gol
        INNER JOIN jogador ON jogador.id_jogador = gol.id_jogador
        INNER JOIN equipe ON equipe.id_equipe = jogador.id_equipe
        WHERE (? IS NULL OR gol.id_partida = ?)
          AND (? IS NULL OR gol.id_jogador = ?)
        ORDER BY gol.id_partida ASC, gol.minuto ASC, gol.id_gol ASC
        """,
        (id_partida, id_partida, id_jogador, id_jogador),
    ).fetchall()


def jogador_participa_da_partida(connection, id_jogador, id_partida):
    return connection.execute(
        """
        SELECT 1
        FROM partida
        INNER JOIN jogador
            ON jogador.id_equipe = partida.id_equipe_mandante
            OR jogador.id_equipe = partida.id_equipe_visitante
        WHERE partida.id_partida = ?
          AND jogador.id_jogador = ?
        """,
        (id_partida, id_jogador),
    ).fetchone() is not None


def create_gol(connection, gol):
    cursor = connection.execute(
        """
        INSERT INTO gol (id_partida, id_jogador, minuto)
        VALUES (?, ?, ?)
        """,
        (gol["id_partida"], gol["id_jogador"], gol["minuto"]),
    )
    return connection.execute(
        """
        SELECT
            gol.id_gol,
            gol.id_partida,
            gol.id_jogador,
            gol.minuto,
            jogador.nome AS nome_jogador,
            equipe.nome AS nome_equipe
        FROM gol
        INNER JOIN jogador ON jogador.id_jogador = gol.id_jogador
        INNER JOIN equipe ON equipe.id_equipe = jogador.id_equipe
        WHERE gol.id_gol = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()


def delete_torneio_gols(connection, id_torneio):
    connection.execute(
        """
        DELETE FROM gol
        WHERE id_partida IN (
            SELECT id_partida FROM partida WHERE id_torneio = ?
        )
        """,
        (id_torneio,),
    )


def delete_players_gols(connection, id_equipe_values):
    if not id_equipe_values:
        return
    placeholders = ", ".join("?" for _ in id_equipe_values)
    connection.execute(
        f"""
        DELETE FROM gol
        WHERE id_jogador IN (
            SELECT id_jogador FROM jogador
            WHERE id_equipe IN ({placeholders})
        )
        """,
        tuple(id_equipe_values),
    )
