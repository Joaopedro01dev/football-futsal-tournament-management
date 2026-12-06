from .matches import list_partidas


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


def get_partidas_report(
    connection,
    id_torneio,
    rodada=None,
    id_equipe=None,
    data_inicio=None,
    data_fim=None,
):
    return list_partidas(
        connection,
        id_torneio,
        rodada,
        id_equipe,
        data_inicio,
        data_fim,
    )
