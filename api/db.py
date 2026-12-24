import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "airports.db"


def _row_to_dict(cursor, row):
    # Return each row as a dictionary: {"column": value}
    return {col[0]: value for col, value in zip(cursor.description, row)}


def get_cursor():
    # Open read-only: the game never changes this data
    conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
    conn.row_factory = _row_to_dict
    return conn, conn.cursor()