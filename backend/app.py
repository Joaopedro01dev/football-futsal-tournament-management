from http.server import ThreadingHTTPServer

from .config import HOST, PORT
from .http_handler import APIHandler


def main():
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
