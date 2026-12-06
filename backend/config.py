from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "torneio.db"
HOST = "127.0.0.1"
PORT = 8000
