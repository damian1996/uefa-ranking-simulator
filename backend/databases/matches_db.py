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

    # === TABLE 3: Matches ===
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS simulated_matches (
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

    # === TABLE 4: Rounds: "" ===
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rounds (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        status TEXT NOT NULL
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
    

def insert_rounds(rounds_per_statuses):
    conn = sqlite3.connect("football.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM rounds")
    for round_name, statuses in rounds_per_statuses.items():
        if 'FINISHED' in statuses and 'UPCOMING' in statuses:
            status = 'IN_PROGRESS'
        elif 'FINISHED' in statuses:
            status = 'FINISHED'
        elif 'UPCOMING' in statuses:
            status = 'UPCOMING'
        else:
            status = 'MISSING'

        cursor.execute("INSERT INTO rounds (name, status) VALUES (?, ?)", (round_name, status))
        conn.commit()
    
    conn.close()
    print(f"Inserted rounds to db.")


def get_unfinished_matches(DB_PATH=None):
    conn = sqlite3.connect(DB_PATH or "football.db")
    cursor = conn.cursor()
    matches = cursor.execute("""
    SELECT 
        m.* 
    FROM matches m
    WHERE m.status = 'UPCOMING'
    """).fetchall()
    conn.close()

    return [m for m in matches]


def get_matches_to_simulate(DB_PATH=None):
    conn = sqlite3.connect(DB_PATH or "football.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    matches = cursor.execute("""
        SELECT 
            m.id,
            m.status,
            m.date,
            m.competition,
            m.phase,
            m.round,
            m.score_home_team,
            m.score_away_team,
            m.home_club_id,
            m.away_club_id,
            hc.name AS home_team,
            ac.name AS away_team,
            hc.logo_base64 AS home_logo,
            ac.logo_base64 AS away_logo
        FROM matches m
        JOIN clubs hc ON m.home_club_id = hc.id
        JOIN clubs ac ON m.away_club_id = ac.id
        WHERE m.status = 'UPCOMING'
    """).fetchall()

    conn.close()

    return [dict(m) for m in matches]


def fetch_all_matches():
    conn = sqlite3.connect("football.db")
    cursor = conn.cursor()
    matches = cursor.execute("""
    SELECT 
        m.* 
    FROM matches m
    """).fetchall()
    conn.close()

    return [m for m in matches]


def fetch_all_rounds():
    conn = sqlite3.connect("football.db")
    cursor = conn.cursor()
    rounds = cursor.execute("""
    SELECT 
        r.*
    FROM rounds r
    """).fetchall()
    conn.close()

    return list(rounds)


def insert_simulated_match(match_data, DB_PATH):
    conn = sqlite3.connect(DB_PATH or "football.db")
    cursor = conn.cursor()
    cursor.execute("""
    INSERT OR REPLACE INTO simulated_matches (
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
    # print(f"Inserted simulated match {match_data['id']}")


def delete_simulated_matches(DB_PATH):
    conn = sqlite3.connect(DB_PATH or "football.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM simulated_matches")
    
    conn.close()
    print(f"Cleaned simulated_matches table.")


def get_all_clubs_in_group_stage(DB_PATH):
    conn = sqlite3.connect(DB_PATH or "football.db")
    cursor = conn.cursor()

    club_ids = cursor.execute("""
    SELECT DISTINCT c.*
    FROM clubs c
    JOIN matches m
        ON c.id = m.home_club_id OR c.id = m.away_club_id
    WHERE m.round = 'GROUP_STANDINGS';                   
    """).fetchall()
    
    conn.close()

    return club_ids

