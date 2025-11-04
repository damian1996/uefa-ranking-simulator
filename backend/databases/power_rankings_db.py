import sqlite3
import json
from difflib import get_close_matches

# === CREATE DATABASE AND TABLE ===
def create_database():
    conn = sqlite3.connect("power_rankings.db")
    cursor = conn.cursor()

    # === TABLE 1: Transfermarkt & Opta ===
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS power_rankings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        club_db_name TEXT NOT NULL,
        club_tf_name TEXT NOT NULL,
        tf_value FLOAT NOT NULL,
        club_opta_name TEXT NOT NULL,
        opta_rank INT NOT NULL
    )
    """)

    conn.commit()
    conn.close()
    print("Database with transfermarkt and opta rankings for clubs created successfully.")


def insert_clubs_ratings(power_rankings_data):
    conn = sqlite3.connect("power_rankings.db")
    cursor = conn.cursor()
    for data in power_rankings_data:
        cursor.execute("INSERT INTO power_rankings (club_db_name, club_tf_name, tf_value, club_opta_name, opta_rank) VALUES (?, ?, ?, ?, ?)",
                    (data['db_name'], data['tf_name'], data['tf_value'], data['opta_name'], data['opta_rank']))
        conn.commit()
    conn.close()