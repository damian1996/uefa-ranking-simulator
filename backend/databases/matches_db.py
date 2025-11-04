import base64
import json
import requests
import sqlite3

# === CREATE DATABASE AND TABLE ===
def create_database():
    conn = sqlite3.connect("football.db")
    cursor = conn.cursor()

    # === TABLE 1: Countries ===
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS countries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        abbrv TEXT NOT NULL,
        name TEXT NOT NULL,
        logo_base64 TEXT NOT NULL
    )
    """)

    # === TABLE 2: Clubs ===
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clubs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        country_id INTEGER NOT NULL,
        logo_base64 TEXT,
        FOREIGN KEY (country_id) REFERENCES countries(id)
    )
    """)

    # === TABLE 3: Matches ===
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS matches (
        id INTEGER PRIMARY KEY,
        status TEXT,
        date TEXT,
        competition TEXT,
        phase TEXT,
        round TEXT,
        score_home_team INTEGER,
        score_away_team INTEGER,
        home_club_id INTEGER,
        away_club_id INTEGER,
        FOREIGN KEY (home_club_id) REFERENCES clubs(id),
        FOREIGN KEY (away_club_id) REFERENCES clubs(id)
    )
    """)

    conn.commit()
    conn.close()
    print("Database with countries, clubs, and matches tables created successfully.")


def insert_country(abbrv, name, logo_base64):
    conn = sqlite3.connect("football.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO countries (abbrv, name, logo_base64) VALUES (?, ?, ?)", (abbrv, name, logo_base64))
    conn.commit()
    country_id = cursor.lastrowid
    conn.close()
    print(f"Inserted country '{name}' with ID {country_id}")
    return country_id


def insert_club(name, country_id, logo_base64):
    conn = sqlite3.connect("football.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO clubs (name, country_id, logo_base64) VALUES (?, ?, ?)",
                   (name, country_id, logo_base64))
    conn.commit()
    club_id = cursor.lastrowid
    conn.close()
    print(f"Inserted club '{name}' with ID {club_id}")
    return club_id


def insert_match(match_data):
    conn = sqlite3.connect("football.db")
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO matches (
        id, status, date, competition, phase, round,
        score_home_team, score_away_team, home_club_id, away_club_id
    )
    VALUES (
        :id, :status, :date, :competition, :phase, :round,
        :score_home_team, :score_away_team, :home_club_id, :away_club_id
    )
    """, match_data)
    conn.commit()
    conn.close()
    print(f"Inserted match {match_data['id']}")

