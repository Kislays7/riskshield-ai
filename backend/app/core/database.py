"""SQLite foundation for the local transaction and review queue."""

import sqlite3
from pathlib import Path

from app.core.config import get_settings


def initialize_database() -> None:
    database_url = get_settings().database_url
    if not database_url.startswith("sqlite:///"):
        return
    database_path = Path(database_url.removeprefix("sqlite:///"))
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS app_metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        connection.execute(
            "INSERT OR IGNORE INTO app_metadata (key, value) VALUES ('schema_version', '1')"
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                transaction_json TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                fraud_probability REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )


def get_connection() -> sqlite3.Connection:
    database_url = get_settings().database_url
    if not database_url.startswith("sqlite:///"):
        raise ValueError("Only SQLite is configured for the development prototype.")
    initialize_database()
    connection = sqlite3.connect(Path(database_url.removeprefix("sqlite:///")))
    connection.row_factory = sqlite3.Row
    return connection
