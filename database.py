# database.py
# This file contains simple SQLite database functions.
# All threat logs are saved in the threat_logs table.

import os
import sqlite3


class DatabaseManager:
    # This class is used to connect with SQLite database.
    def __init__(self):
        # Keep the database inside the database folder.
        self.database_folder = "database"
        self.database_file = os.path.join(self.database_folder, "threats.db")

        # Create database folder if it is missing.
        if not os.path.exists(self.database_folder):
            os.makedirs(self.database_folder)

    def create_table(self):
        # Create table using a simple SQL query.
        connection = sqlite3.connect(self.database_file)
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS threat_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                time TEXT,
                threat_type TEXT,
                message TEXT,
                risk_level INTEGER
            )
        """)

        connection.commit()
        connection.close()

    def add_log(self, time, threat_type, message, risk_level):
        # Add one threat log into the table.
        connection = sqlite3.connect(self.database_file)
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO threat_logs (time, threat_type, message, risk_level)
            VALUES (?, ?, ?, ?)
        """, (time, threat_type, message, risk_level))

        connection.commit()
        connection.close()

    def get_latest_logs(self, limit=50):
        # Get latest logs from the database.
        connection = sqlite3.connect(self.database_file)
        cursor = connection.cursor()

        cursor.execute("""
            SELECT time, threat_type, message, risk_level
            FROM threat_logs
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()
        connection.close()

        return rows

    def count_logs(self):
        # Count total logs in the table.
        connection = sqlite3.connect(self.database_file)
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM threat_logs")
        count = cursor.fetchone()[0]

        connection.close()
        return count
