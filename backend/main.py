import json
import os
import sqlite3

from copy import deepcopy
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Tuple, Optional

from rules import compute_points_per_club
from databases.consts import ROUNDS_DB_TO_NAMES
from databases.matches_db import (
    delete_simulated_matches,
    get_all_clubs_in_group_stage,
    get_matches_to_simulate, 
    insert_simulated_match
)
from simulations import simulate_match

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
POWER_RANKING_DB_PATH = os.path.join("..", "power_rankings.db")


def check_club_result_in_match(match: Dict, club_id: int) -> Optional[str]:
    if match.get('status') == 'FINISHED':
        played_home = True if match.get('home_club_id') == club_id else False
        result = (match.get('score_home_team'), match.get('score_away_team'))
        if (result[0] > result[1] and played_home) or (result[0] < result[1] and not played_home):
            return 'WIN'
        elif result[0] == result[1]:
            return 'DRAW'
        else:
            return 'LOSS'
    else:
        return None


# === Helper function to get DB connection ===
def get_db_connection(path):
    if not os.path.exists(os.path.join(os.getcwd(), path)):
        path = path.replace('../', '')

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row  # allows column access by name
    return conn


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
    conn = get_db_connection(DB_PATH)
    countries = conn.execute("SELECT * FROM countries").fetchall()
    conn.close()
    return [dict(row) for row in countries]


# === ROUTE 2: Get all clubs ===
@app.get("/clubs", response_model=List[Dict])
def get_clubs():
    conn = get_db_connection(DB_PATH)
    clubs = conn.execute("""
        SELECT clubs.*, countries.name AS country_name, countries.abbrv AS country_abbrv
        FROM clubs
        JOIN countries ON clubs.country_id = countries.id
    """).fetchall()
    conn.close()
    return [dict(row) for row in clubs]


@app.get("/clubs/{country_code}", response_model=List[Dict])
def get_clubs_per_country(country_code: str): # TODO check if correct function is called
    conn = get_db_connection(DB_PATH)
    clubs = conn.execute("""
        SELECT clubs.*, countries.name AS country_name, countries.abbrv AS country_abbrv
        FROM clubs
        JOIN countries ON clubs.country_id = countries.id
        WHERE country_abbrv = ?
    """, (country_code,)).fetchall()
    conn.close()

    return [dict(row) for row in clubs]


@app.get("/clubs2/{country}", response_model=List[Dict])
def get_clubs_per_country(country: str):
    conn = get_db_connection(DB_PATH)
    clubs = conn.execute("""
        SELECT clubs.*, countries.name AS country_name, countries.abbrv AS country_abbrv
        FROM clubs
        JOIN countries ON clubs.country_id = countries.id
        WHERE country_name = ?
    """, (country,)).fetchall()
    conn.close()

    return [dict(row) for row in clubs]


# === ROUTE 3: Get all matches ===
@app.get("/matches", response_model=List[Dict])
def get_matches():
    conn = get_db_connection(DB_PATH)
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
@app.get("/matches/{club_id}", response_model=List[Dict])
def get_matches_by_club(club_id: int):
    conn = get_db_connection(DB_PATH)
    
    real_matches = conn.execute("""
        SELECT m.*
        FROM matches m
        WHERE m.status = 'FINISHED' AND (m.home_club_id = ? OR m.away_club_id = ?)
    """, (club_id, club_id)).fetchall()
    
    simulated_matches = conn.execute("""
        SELECT sm.*
        FROM simulated_matches sm
        WHERE sm.home_club_id = ? OR sm.away_club_id = ?                             
    """, (club_id, club_id)).fetchall()

    conn.close()

    if real_matches is None:
        raise HTTPException(status_code=404, detail="Match not found")

    # Convert to dict and mark simulated flag
    results = []

    for row in real_matches:
        match_dict = dict(row)
        match_dict["simulated"] = False
        results.append(match_dict)

    for row in simulated_matches or []:
        match_dict = dict(row)
        match_dict["simulated"] = True
        results.append(match_dict)

    return results


# === ROUTE 4: Get a single match by ID ===
@app.get("/matches/{match_id}", response_model=Dict)
def get_match_by_id(match_id: int):
    conn = get_db_connection(DB_PATH)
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
def get_matches_by_competition_and_round(competition_name: str, round_name: str):
    conn = get_db_connection(DB_PATH)
    # print(competition_name, round_name)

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

    # print('Cha', [dict(m).get('date') for m in matches][:2])
    return [dict(m) for m in matches]


# === ROUTE 4: Get a single match by ID ===
@app.get("/matches/{competition_name}", response_model=List[Dict])
def get_matches_by_competition(competition_name: str, round_name: str):
    conn = get_db_connection(DB_PATH)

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


@app.get("/matches/{country_name}", response_model=List[Dict])
def get_matches_by_country(country_name: str):
    conn = get_db_connection(DB_PATH)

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
        WHERE m.country = ?
    """, (country_name)).fetchall()
    conn.close()

    if matches is None:
        raise HTTPException(status_code=404, detail="Match not found")

    return [dict(m) for m in matches]


# @app.get("/country_points_curr_season", response_model=Tuple[float, List[Dict], List[Dict]])
# def get_points_for_country_curr_season(country_name: str):
#     clubs = get_clubs_per_country(country_name)
#     nr_of_clubs = len(clubs)
#     points_for_clubs = {}
#     logos_for_clubs = {}
#     points_for_country = 0.0
    
#     for club in clubs:
#         stats_per_club = []
#         club_id = club.get('id')
#         matches_per_club = get_matches_by_club(club_id)
#         if len(matches_per_club) == 0:
#             nr_of_clubs -= 1
#             continue
        
#         for m in matches_per_club:
#             res = check_club_result_in_match(m, club_id)
#             if res:
#                 stats_per_club.append({
#                     'result': res,
#                     'phase': m.get('phase'),
#                     'competition': m.get('competition'),
#                     'simulated': m.get('simulated')
#                 })
        
#         p = compute_points_per_club(stats_per_club) / nr_of_clubs
#         points_for_clubs[club.get('name')] = p
#         points_for_country += p
#         logos_for_clubs[club.get('name')] = club.get('logo_base64')

#     return points_for_country, points_for_clubs, logos_for_clubs

# # === ROUTE 5
@app.get(
    "/country_points_curr_season",
    response_model=Tuple[
        float, Dict[str, float],
        float, Dict[str, float],
        Dict[str, str]
    ]
)
def get_points_for_country_curr_season(country_name: str):
    clubs = get_clubs_per_country(country_name)
    nr_of_clubs = len(clubs)

    # RESULTS FOR BOTH MODES
    points_for_clubs_real = {}
    points_for_clubs_sim = {}
    points_for_country_real = 0.0
    points_for_country_sim = 0.0
    logos_for_clubs = {}

    for club in clubs:
        club_id = club.get("id")
        logos_for_clubs[club.get("name")] = club.get("logo_base64")

        matches = get_matches_by_club(club_id)
        if len(matches) == 0:
            nr_of_clubs -= 1
            continue

        # Separate real and simulated matches
        real_matches = [m for m in matches if not m.get("simulated")]
        sim_matches = [m for m in matches if m.get("simulated")]

        # Build stats separately
        stats_real = []
        stats_sim  = []

        for matches, is_sim in [(real_matches, False), (sim_matches, True)]:
            for m in matches:
                res = check_club_result_in_match(m, club_id)
                if res:
                    (stats_sim if is_sim else stats_real).append({
                        'result': res,
                        'phase': m.get('phase'),
                        'competition': m.get('competition'),
                        'simulated': is_sim
                    })

        # Compute points separately
        p_real = compute_points_per_club(stats_real) / nr_of_clubs if stats_real else 0
        p_sim  = compute_points_per_club(stats_sim)  / nr_of_clubs if stats_sim  else 0

        points_for_clubs_real[club.get("name")] = p_real
        points_for_clubs_sim[club.get("name")]  = p_real + p_sim

        points_for_country_real += p_real
        points_for_country_sim  += p_sim

    return (
        points_for_country_real,
        points_for_clubs_real,
        points_for_country_sim,
        points_for_clubs_sim,
        logos_for_clubs
    )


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
            country_stats["ratings_with_sim"] = deepcopy(country_stats["ratings"])
            logo = country_code_to_logo.get(country_stats["code"], None) 
            (
                curr_season_points_real, 
                clubs_points_real,
                curr_season_points_sim,
                clubs_points_sim,
                clubs_logos
            ) = get_points_for_country_curr_season(country_stats["name"])
            
            country_stats["ratings"].append(round(curr_season_points_real, 3))
            country_stats["ratings_with_sim"].append(round(curr_season_points_real + curr_season_points_sim, 3))
            country_stats["clubs_points"] = clubs_points_real
            country_stats["clubs_points_with_sim"] = clubs_points_sim
            country_stats["clubs_logos"] = clubs_logos
            country_stats["logo"] = logo if logo else country_code_to_logo["POL"]

        return rankings


@app.get("/league_tables", response_model=Tuple[Dict[str, List], Dict[str, List]])
def get_league_phases_tables():
    def compute_stats(matches, club_id_to_name, club_id): 
        matches_history = []
        for m in matches:
            h_club_id, a_club_id = m.get('home_club_id'), m.get('away_club_id')
            home = club_id == h_club_id
            h_score, a_score = m.get('score_home_team'), m.get('score_away_team')
            if h_score == a_score:
                res = 'D'
            else:
                res = 'W' if (home and h_score > a_score) or (not home and h_score < a_score) else 'L'

            matches_history.append({
                'result': res, 
                'played_home': home, 
                'home_name': club_id_to_name[h_club_id], 
                'away_name': club_id_to_name[a_club_id], 
                'home_score': h_score, 
                'away_score': a_score,
                'str_result': f'{club_id_to_name[h_club_id]} {h_score}:{a_score} {club_id_to_name[a_club_id]}'
            })
        
        return matches_history

    tournaments_results = {'UCL': [], 'UEL': [], 'UECL': []}
    tournamets_results_with_sims = {'UCL': [], 'UEL': [], 'UECL': []}
    club_ids = [
        {'id': c[0], 'name': c[1], 'logo': c[3]} 
        for c in get_all_clubs_in_group_stage(DB_PATH)
    ]
    clubs_id_to_name = {club.get('id'): club.get('name') for club in club_ids}

    for club in club_ids:
        all_matches = get_matches_by_club(club.get('id'))
        matches_with_sims = [m for m in all_matches if m.get('round') == 'GROUP_STANDINGS']
        if not len(matches_with_sims):
            continue
        
        matches = [m for m in matches_with_sims if not m.get('simulated')]

        tournament = matches[0]['competition']


        stats = compute_stats(matches, clubs_id_to_name, club.get('id'))
        stats_with_sims = compute_stats(matches_with_sims, clubs_id_to_name, club.get('id'))
        tournaments_results[tournament].append({
            'club_name': club.get('name'),
            'logo': club.get('logo'),
            'played': len(matches),
            'win': sum([s['result'] == 'W' for s in stats]),
            'draw': sum([s['result'] == 'D' for s in stats]),
            'loss': sum([s['result'] == 'L' for s in stats]),
            'scored': sum([s['home_score'] if s['played_home'] else s['away_score'] for s in stats]),
            'conceded': sum([s['away_score'] if s['played_home'] else s['home_score'] for s in stats]),
            'points': 3 * sum([s['result'] == 'W' for s in stats]) + sum([s['result'] == 'D' for s in stats]),
            'matches_history': [(s['result'], s['str_result']) for s in stats]
        })

        tournaments_results[tournament].sort(
            key=lambda x: (
                x['points'], 
                x['scored'] - x['conceded']
            ),
            reverse=True
        )
                
        tournamets_results_with_sims[tournament].append({
            'club_name': club.get('name'),
            'logo': club.get('logo'),
            'played': len(matches),
            'win': sum([s['result'] == 'W' for s in stats_with_sims]),
            'draw': sum([s['result'] == 'D' for s in stats_with_sims]),
            'loss': sum([s['result'] == 'L' for s in stats_with_sims]),
            'scored': sum([s['home_score'] if s['played_home'] else s['away_score'] for s in stats_with_sims]),
            'conceded': sum([s['away_score'] if s['played_home'] else s['home_score'] for s in stats_with_sims]),
            'points': 3 * sum([s['result'] == 'W' for s in stats_with_sims]) + sum([s['result'] == 'D' for s in stats_with_sims]),
            'matches_history': [(s['result'], s['str_result']) for s in stats_with_sims]
        })

        tournamets_results_with_sims[tournament].sort(
            key=lambda x: (
                x['points'], 
                x['scored'] - x['conceded']
            ),
            reverse=True
        )

    return tournaments_results, tournamets_results_with_sims


@app.get("/rounds/{mode}", response_model=List[str])
def get_rounds(mode):    
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    rounds = cursor.execute("""
    SELECT 
        r.name, r.status
    FROM rounds r
    """).fetchall()
    conn.close()

    rounds_info = [tuple(info) for info in rounds]
    
    if mode == 'past':
        return [
            ROUNDS_DB_TO_NAMES[round_name] for (round_name, status) in rounds_info
            if status in ['FINISHED', 'IN_PROGRESS']
        ]
    elif mode == 'future':
        return [
            ROUNDS_DB_TO_NAMES[round_name] for (round_name, status) in rounds_info
            if status in ['IN_PROGRESS', 'UPCOMING', 'MISSING']
        ]


@app.get("/simulated_matches", response_model=List[Dict])
def get_simulated_matches(DB_PATH):
    conn = sqlite3.connect(DB_PATH or "football.db")
    cursor = conn.cursor()

    simulated_matches = cursor.execute("SELECT * FROM simulated_matches")
    
    conn.close()
    print(f"Cleaned simulated_matches table.")

    return [dict(m) for m in simulated_matches]


@app.post("/simulate/{method}", response_model=List[Dict])
def simulate_matches(method: str):
    '''
    modes: [transfermarkt, opta, random, mixed]
    '''
    conn = get_db_connection(POWER_RANKING_DB_PATH)  
    cursor = conn.cursor()
    power_rankings_for_clubs = cursor.execute("""
    SELECT 
        p.club_db_name, p.tf_value, p.opta_rank
    FROM power_rankings p
    """).fetchall()
    conn.close()

    delete_simulated_matches(DB_PATH)

    upcoming_matches = get_matches_to_simulate(DB_PATH)
    power_rankings_for_clubs = {tuple(info)[0]:tuple(info) for info in power_rankings_for_clubs}

    all_simulated_matches = []
    for match in upcoming_matches:
        simulated_match = simulate_match(
            power_rankings_for_clubs[match.get('home_team')],
            power_rankings_for_clubs[match.get('away_team')],
            method,
            match
        )

        insert_simulated_match(simulated_match, DB_PATH)
        all_simulated_matches.append(simulated_match)

    return [dict(row) for row in all_simulated_matches]


@app.post("/delete_simulations", response_model=None)
def clean_matches():
    delete_simulated_matches(DB_PATH)