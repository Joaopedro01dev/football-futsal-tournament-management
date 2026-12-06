from http.server import ThreadingHTTPServer

if __package__:
    from .config import HOST, PORT
    from .database import initialize_database
    from .http_handler import APIHandler
else:
    from config import HOST, PORT
    from database import initialize_database
    from http_handler import APIHandler


def main():
    database_path = initialize_database()
    print(f"Banco SQLite pronto: {database_path}")

    server = ThreadingHTTPServer((HOST, PORT), APIHandler)
    print(f"Servidor iniciado em http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando servidor...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()