import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "viajes_aventura.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'client',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS destinations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                country TEXT NOT NULL,
                description TEXT NOT NULL,
                cost REAL NOT NULL CHECK(cost >= 0)
            );

            CREATE TABLE IF NOT EXISTS packages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                base_cost REAL NOT NULL CHECK(base_cost >= 0),
                capacity INTEGER NOT NULL CHECK(capacity >= 1),
                available INTEGER NOT NULL DEFAULT 1 CHECK(available IN (0,1))
            );

            CREATE TABLE IF NOT EXISTS package_destinations (
                package_id INTEGER NOT NULL,
                destination_id INTEGER NOT NULL,
                PRIMARY KEY(package_id, destination_id),
                FOREIGN KEY(package_id) REFERENCES packages(id) ON DELETE CASCADE,
                FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                package_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'confirmed',
                total_cost REAL NOT NULL CHECK(total_cost >= 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(package_id) REFERENCES packages(id)
            );
            """
        )
