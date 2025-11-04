import sqlite3
import json

# -----------------------------
# Database setup and functions
# -----------------------------

def create_connection(db_name="clubs.db"):
    """Create or connect to an SQLite database."""
    conn = sqlite3.connect(db_name)
    return conn


def create_table(conn):
    """Create clubs table if not exists."""
    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS clubs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                url TEXT NOT NULL,
                country TEXT NOT NULL
            )
        """)


def insert_club(conn, name, url, country):
    """Insert a new club or ignore if it already exists."""
    with conn:
        conn.execute("""
            INSERT OR IGNORE INTO clubs (name, url, country)
            VALUES (?, ?, ?)
        """, (name, url, country))


def update_club(conn, name, url=None, country=None):
    """Update existing club info by name."""
    with conn:
        if url and country:
            conn.execute("UPDATE clubs SET url = ?, country = ? WHERE name = ?", (url, country, name))
        elif url:
            conn.execute("UPDATE clubs SET url = ? WHERE name = ?", (url, name))
        elif country:
            conn.execute("UPDATE clubs SET country = ? WHERE name = ?", (country, name))


def list_clubs(conn):
    """List all clubs."""
    cursor = conn.execute("SELECT id, name, url, country FROM clubs")
    return cursor.fetchall()

def list_clubs_per_country(conn, country):
    cursor = conn.execute("SELECT id, name, url, country FROM clubs WHERE country = ?", (country))
    return cursor.fetchall()


def create_database():
    conn = sqlite3.connect("european_football.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS matches (
        id INTEGER PRIMARY KEY,
        status TEXT,
        away_team TEXT,
        home_team TEXT,
        date TEXT,
        competition TEXT,
        phase TEXT,
        round TEXT,
        score_away_team INTEGER,
        score_home_team INTEGER,
        away_logo_url TEXT,
        away_country_logo_url TEXT,
        away_country TEXT,
        home_logo_url TEXT,
        home_country_logo_url TEXT,
        home_country TEXT
    )
    """)

    conn.commit()
    conn.close()
    print("Database and table created successfully.")

# === INSERT FUNCTION ===
def insert_match(match_data):
    """
    match_data should be a dict containing keys:
    id, status, away_team, home_team, date, competition, phase, round,
    score_away_team, score_home_team, away_logo_url, away_country_logo_url,
    away_country, home_logo_url, home_country_logo_url, home_country
    """
    conn = sqlite3.connect("matches.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT OR REPLACE INTO matches (
        id, status, away_team, home_team, date, competition, phase, round,
        score_away_team, score_home_team, away_logo_url, away_country_logo_url,
        away_country, home_logo_url, home_country_logo_url, home_country
    )
    VALUES (
        :id, :status, :away_team, :home_team, :date, :competition, :phase, :round,
        :score_away_team, :score_home_team, :away_logo_url, :away_country_logo_url,
        :away_country, :home_logo_url, :home_country_logo_url, :home_country
    )
    """, match_data)

    conn.commit()
    conn.close()
    print(f"Match {match_data['id']} inserted/updated successfully.")

# -----------------------------
# Main logic
# -----------------------------

def main():
    conn = create_connection()
    create_table(conn)

    # Insert clubs from JSON
    for club in clubs_json:
        insert_club(conn, club["name"], club["url"], club["country"])

    # Example updates/inserts
    update_club(conn, "Ajax", country="Netherlands")  # Update Ajax's country name
    insert_club(conn, "Barcelona", "/uefachampionsleague/clubs/50080--barcelona/", "ESP")

    # Show all clubs
    for row in list_clubs(conn):
        print(row)

    conn.close()
