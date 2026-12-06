def list_jogadores(connection, id_equipe=None):
    sql = """
        SELECT id_jogador, id_equipe, nome, numero_camisa
        FROM jogador
        WHERE (? IS NULL OR id_equipe = ?)
        ORDER BY nome COLLATE NOCASE ASC, id_jogador ASC
    """
    return connection.execute(sql, (id_equipe, id_equipe)).fetchall()


def jogador_exists(connection, id_jogador):
    return connection.execute(
        "SELECT 1 FROM jogador WHERE id_jogador = ?",
        (id_jogador,),
    ).fetchone() is not None


def delete_players_from_orphan_teams(connection, id_equipe_values):
    if not id_equipe_values:
        return
    placeholders = ", ".join("?" for _ in id_equipe_values)
    connection.execute(
        f"DELETE FROM jogador WHERE id_equipe IN ({placeholders})",
        tuple(id_equipe_values),
    )


def create_jogador(connection, jogador):
    cursor = connection.execute(
        """
        INSERT INTO jogador (id_equipe, nome, numero_camisa)
        VALUES (?, ?, ?)
        """,
        (jogador["id_equipe"], jogador["nome"], jogador["numero_camisa"]),
    )
    return connection.execute(
        """
        SELECT id_jogador, id_equipe, nome, numero_camisa
        FROM jogador
        WHERE id_jogador = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()
