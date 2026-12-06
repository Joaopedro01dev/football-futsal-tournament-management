"""Ponto de entrada local do backend; a API pode importar as funções do banco."""

if __package__:
    from .database import DATABASE_PATH, get_connection, initialize_database
else:  # Permite também executar: python backend/app.py
    from database import DATABASE_PATH, get_connection, initialize_database


def main() -> None:
    database_path = initialize_database()
    print(f"Banco SQLite pronto: {database_path}")


if __name__ == "__main__":
    main()
