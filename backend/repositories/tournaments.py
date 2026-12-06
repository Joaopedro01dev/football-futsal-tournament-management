def list_torneios(connection):
    sql = """
        SELECT id_torneio, nome, modalidade, data_inicio, data_fim, status
        FROM torneio
        ORDER BY nome COLLATE NOCASE ASC, id_torneio ASC
    """
    return connection.execute(sql).fetchall()


def create_torneio(connection, torneio):
    cursor = connection.execute(
        """
        INSERT INTO torneio (nome, modalidade, data_inicio, data_fim, status)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            torneio["nome"],
            torneio["modalidade"],
            torneio["data_inicio"],
            torneio["data_fim"],
            torneio["status"],
        ),
    )
    return connection.execute(
        """
        SELECT id_torneio, nome, modalidade, data_inicio, data_fim, status
        FROM torneio
        WHERE id_torneio = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()


def torneio_exists(connection, id_torneio):
    return connection.execute(
        "SELECT 1 FROM torneio WHERE id_torneio = ?",
        (id_torneio,),
    ).fetchone() is not None


def get_torneio_team_ids(connection, id_torneio):
    rows = connection.execute(
        "SELECT id_equipe FROM torneio_equipe WHERE id_torneio = ?",
        (id_torneio,),
    ).fetchall()
    return [row["id_equipe"] for row in rows]


def delete_torneio(connection, id_torneio):
    connection.execute("DELETE FROM torneio WHERE id_torneio = ?", (id_torneio,))
