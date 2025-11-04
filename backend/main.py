from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import json
import sqlite3
import os
from typing import List, Dict

app = FastAPI(title="European Football Data API")

# === Allow CORS so your React app can call this API ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change "*" to your React app's origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = "/football.db"
DB_PATH = os.path.join("..", "football.db")

# === Helper function to get DB connection ===
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # allows column access by name
    return conn

def get_current_season_points(country_code):
    pass

@app.get("/competitions", response_model=List[str])
def get_competitions() -> List[str]:
    return [
        'UCL',
        'UEL',
        'UECL'
    ]

@app.get("/rounds", response_model=List[str])
def get_rounds_in_competition() -> List[str]:
    return [
        "FIRST_QUALIFYING",
        "SECOND_QUALIFYING",
        "THIRD_QUALIFYING",
        "PLAY_OFF",
        "GROUP_STANDINGS"
    ]

# === ROUTE 1: Get all countries ===
@app.get("/countries", response_model=List[Dict])
def get_countries():
    conn = get_db_connection()
    countries = conn.execute("SELECT * FROM countries").fetchall()
    conn.close()
    return [dict(row) for row in countries]


# === ROUTE 2: Get all clubs ===
@app.get("/clubs", response_model=List[Dict])
def get_clubs():
    conn = get_db_connection()
    clubs = conn.execute("""
        SELECT clubs.*, countries.name AS country_name, countries.abbrv AS country_abbrv
        FROM clubs
        JOIN countries ON clubs.country_id = countries.id
    """).fetchall()
    conn.close()
    return [dict(row) for row in clubs]


@app.get("/clubs/{countryCode}", response_model=List[Dict])
def get_clubs_per_country(countryCode: str):
    conn = get_db_connection()
    clubs = conn.execute("""
        SELECT clubs.*, countries.name AS country_name, countries.abbrv AS country_abbrv
        FROM clubs
        JOIN countries ON clubs.country_id = countries.id
        WHERE country_name = ?
    """, (countryCode,)).fetchall()
    conn.close()

    return [dict(row) for row in clubs]


# === ROUTE 3: Get all matches ===
@app.get("/matches", response_model=List[Dict])
def get_matches():
    conn = get_db_connection()
    matches = conn.execute("""
        SELECT 
            m.id,
            m.status,
            m.date,
            m.competition,
            m.phase,
            m.round,
            m.score_home_team,
            m.score_away_team,
            hc.name AS home_team,
            ac.name AS away_team,
            hc.logo_base64 AS home_logo,
            ac.logo_base64 AS away_logo
        FROM matches m
        JOIN clubs hc ON m.home_club_id = hc.id
        JOIN clubs ac ON m.away_club_id = ac.id
    """).fetchall()
    conn.close()
    return [dict(row) for row in matches]


# === ROUTE 4: Get a single match by ID ===
@app.get("/matches/{club_id}", response_model=Dict)
def get_matches_by_club(club_id: int):
    conn = get_db_connection()
    match = conn.execute("""
        SELECT 
            m.*,
            hc.name AS home_team,
            ac.name AS away_team,
            hc.logo_base64 AS home_logo,
            ac.logo_base64 AS away_logo
        FROM matches m
        JOIN clubs hc ON m.home_club_id = hc.id
        JOIN clubs ac ON m.away_club_id = ac.id
        WHERE m.home_club_id = ? OR m.away_club_id = ?
    """, (club_id,)).fetchall()
    conn.close()

    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    return dict(match)

# === ROUTE 4: Get a single match by ID ===
@app.get("/matches/{match_id}", response_model=Dict)
def get_match_by_id(match_id: int):
    conn = get_db_connection()
    match = conn.execute("""
        SELECT 
            m.*,
            hc.name AS home_team,
            ac.name AS away_team
        FROM matches m
        JOIN clubs hc ON m.home_club_id = hc.id
        JOIN clubs ac ON m.away_club_id = ac.id
        WHERE m.id = ?
    """, (match_id,)).fetchone()
    conn.close()

    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    return dict(match)

# === ROUTE 4: Get a single match by ID ===
@app.get("/matches/{competition_name}/{round_name}", response_model=List[Dict])
def get_matches_by_competition(competition_name: str, round_name: str):
    conn = get_db_connection()

    matches = conn.execute("""
        SELECT 
            m.*,
            hc.name AS home_team,
            ac.name AS away_team,
            hc.logo_base64 AS home_logo,
            ac.logo_base64 AS away_logo
        FROM matches m
        JOIN clubs hc ON m.home_club_id = hc.id
        JOIN clubs ac ON m.away_club_id = ac.id
        WHERE m.competition = ? AND m.round = ?
    """, (competition_name, round_name)).fetchall()
    conn.close()

    if matches is None:
        raise HTTPException(status_code=404, detail="Match not found")

    return [dict(m) for m in matches]

# === ROUTE 4: Get a single match by ID ===
@app.get("/matches/{competition_name}", response_model=List[Dict])
def get_matches_by_competition(competition_name: str, round_name: str):
    conn = get_db_connection()

    matches = conn.execute("""
        SELECT 
            m.*,
            hc.name AS home_team,
            ac.name AS away_team,
            hc.logo_base64 AS home_logo,
            ac.logo_base64 AS away_logo
        FROM matches m
        JOIN clubs hc ON m.home_club_id = hc.id
        JOIN clubs ac ON m.away_club_id = ac.id
        WHERE m.competition = ? AND m.round = ?
    """, (competition_name, round_name)).fetchall()
    conn.close()

    if matches is None:
        raise HTTPException(status_code=404, detail="Match not found")

    return [dict(m) for m in matches]

# === ROUTE 5
@app.get("/rankings", response_model=List[Dict])
def get_points_for_all_countries():
    countries_info = get_countries()
    country_code_to_logo = {
        info['abbrv']: info['logo_base64']
        for info in countries_info
    }

    path = "../data/uefa_coeffs.json"
    with open(path, "r") as f:
        rankings = json.load(f)
        
        for country_stats in rankings:
            logo = country_code_to_logo.get(country_stats["code"], None) 
            current_season_points = get_current_season_points(country_stats["code"])
            country_stats["ratings"].append(0.0)
            country_stats["logo"] = logo if logo else country_code_to_logo["POL"]
        return rankings
