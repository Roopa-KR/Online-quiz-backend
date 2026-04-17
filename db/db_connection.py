import sqlite3
from pathlib import Path


class DatabaseConnection:
    def __init__(self, db_name="exhub.db"):
        self.db_path = Path(__file__).resolve().parent / db_name

    def get_connection(self):
        try:
            connection = sqlite3.connect(self.db_path)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            return connection
        except sqlite3.Error as error:
            raise RuntimeError(f"Database connection error: {error}") from error


def get_db_path():
    return Path(__file__).resolve().parent / "exhub.db"