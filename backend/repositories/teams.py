def list_equipes(connection, id_torneio=None):
    sql = """
        SELECT equipe.id_equipe, equipe.nome, torneio_equipe.id_torneio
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


def equipe_exists(connection, id_equipe):
    return connection.execute(
        "SELECT 1 FROM equipe WHERE id_equipe = ?",
        (id_equipe,),
    ).fetchone() is not None


def create_equipe(connection, nome):
    cursor = connection.execute("INSERT INTO equipe (nome) VALUES (?)", (nome,))
    return connection.execute(
        "SELECT id_equipe, nome FROM equipe WHERE id_equipe = ?",
        (cursor.lastrowid,),
    ).fetchone()


def torneio_equipe_exists(connection, id_torneio, id_equipe):
    return connection.execute(
        """
        SELECT 1 FROM torneio_equipe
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
        SELECT torneio_equipe.id_torneio,
               torneio_equipe.id_equipe,
               equipe.nome AS nome_equipe
        FROM torneio_equipe
        INNER JOIN equipe ON equipe.id_equipe = torneio_equipe.id_equipe
        WHERE torneio_equipe.id_torneio = ?
          AND torneio_equipe.id_equipe = ?
        """,
        (id_torneio, id_equipe),
    ).fetchone()


def equipe_tem_partidas(connection, id_torneio, id_equipe):
    return connection.execute(
        """
        SELECT 1 FROM partida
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


def delete_orphan_teams(connection, id_equipe_values):
    if not id_equipe_values:
        return
    placeholders = ", ".join("?" for _ in id_equipe_values)
    connection.execute(
        f"""
        DELETE FROM equipe
        WHERE id_equipe IN ({placeholders})
          AND NOT EXISTS (
              SELECT 1 FROM torneio_equipe
              WHERE torneio_equipe.id_equipe = equipe.id_equipe
          )
        """,
        tuple(id_equipe_values),
    )


def get_orphan_team_ids(connection, id_equipe_values):
    if not id_equipe_values:
        return []
    placeholders = ", ".join("?" for _ in id_equipe_values)
    rows = connection.execute(
        f"""
        SELECT equipe.id_equipe
        FROM equipe
        WHERE equipe.id_equipe IN ({placeholders})
          AND NOT EXISTS (
              SELECT 1 FROM torneio_equipe
              WHERE torneio_equipe.id_equipe = equipe.id_equipe
          )
        """,
        tuple(id_equipe_values),
    ).fetchall()
    return [row["id_equipe"] for row in rows]


def delete_torneio_team_links(connection, id_torneio):
    connection.execute(
        "DELETE FROM torneio_equipe WHERE id_torneio = ?",
        (id_torneio,),
    )
