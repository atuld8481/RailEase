"""SQLite database setup and connection helpers."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("railway.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS trains (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                source TEXT NOT NULL,
                destination TEXT NOT NULL,
                available_seats INTEGER NOT NULL CHECK (available_seats >= 0),
                fare REAL NOT NULL CHECK (fare >= 0)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pnr TEXT NOT NULL UNIQUE,
                train_id INTEGER NOT NULL,
                passenger_name TEXT NOT NULL,
                passenger_age INTEGER NOT NULL CHECK (passenger_age > 0),
                seats INTEGER NOT NULL CHECK (seats > 0),
                total_fare REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'CONFIRMED'
                    CHECK (status IN ('CONFIRMED', 'CANCELLED')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                FOREIGN KEY (train_id) REFERENCES trains(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        # Backward-compatible migration for the CLI version of this project.
        columns = {row["name"] for row in connection.execute("PRAGMA table_info(bookings)")}
        if "user_id" not in columns:
            connection.execute("ALTER TABLE bookings ADD COLUMN user_id INTEGER")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


        connection.execute("""
            CREATE TABLE IF NOT EXISTS live_demo_bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pnr TEXT NOT NULL UNIQUE,
                user_id INTEGER NOT NULL,
                train_number TEXT NOT NULL,
                train_name TEXT NOT NULL,
                source TEXT NOT NULL,
                destination TEXT NOT NULL,
                journey_date TEXT NOT NULL,
                departure TEXT,
                arrival TEXT,
                passenger_name TEXT NOT NULL,
                passenger_age INTEGER NOT NULL CHECK (passenger_age > 0),
                seats INTEGER NOT NULL CHECK (seats BETWEEN 1 AND 6),
                total_fare REAL NOT NULL CHECK (total_fare >= 0),
                status TEXT NOT NULL DEFAULT 'CONFIRMED'
                    CHECK (status IN ('CONFIRMED', 'CANCELLED')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        count = connection.execute("SELECT COUNT(*) FROM trains").fetchone()[0]
        if count == 0:
            sample_trains = [
                ("Shatabdi Express", "New Delhi", "Lucknow", 40, 850.00),
                ("Gomti Express", "Lucknow", "New Delhi", 35, 620.00),
                ("Intercity Express", "Kanpur", "Lucknow", 50, 180.00),
                ("Rajdhani Express", "New Delhi", "Mumbai", 30, 2100.00),
                ("Duronto Express", "Kolkata", "New Delhi", 25, 1650.00),
                ("Chitrakoot Express", "Lucknow", "Kanpur", 45, 210.00),
            ]
            connection.executemany("""
                INSERT INTO trains (name, source, destination, available_seats, fare)
                VALUES (?, ?, ?, ?, ?)
            """, sample_trains)
