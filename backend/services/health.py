from ..database import connect_db


def check_database():
    connection = connect_db()
    try:
        connection.execute("SELECT 1").fetchone()
    finally:
        connection.close()
