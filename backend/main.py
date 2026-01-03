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

    real_matches_ids = set([dict(m).get('id') for m in real_matches])

    for row in real_matches:
        match_dict = dict(row)
        match_dict["simulated"] = False
        results.append(match_dict)

    for row in simulated_matches or []:
        match_dict = dict(row)
        match_dict["simulated"] = True

        if match_dict.get('id') in real_matches_ids:
            continue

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


# # === ROUTE 5
@app.get(
    "/country_points_curr_season",
    response_model=Tuple[
        float, Dict[str, float],
        float, Dict[str, float],
        Dict[str, str]
    ]
)
def get_points_for_country_curr_season(country_name: str, league_tables: Dict, league_tables_with_sims: Dict):
    def get_club_group_stage_stats(league_tables):
        if not league_tables: return None

        for competition, clubs_positions in league_tables.items():
            if club_id in clubs_positions:
                return {
                    'pos': clubs_positions[club_id]['pos'],
                    'played': clubs_positions[club_id]['played'],
                    'competition_name': competition
                }

        return None
    
    clubs = get_clubs_per_country(country_name)
    nr_of_clubs = len(clubs)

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
        stats_sim = []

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

        group_stats = get_club_group_stage_stats(league_tables)
        p_real = compute_points_per_club(
            stats_real, group_stats=group_stats
        ) / nr_of_clubs if stats_real else 0

        group_stats_sims = get_club_group_stage_stats(league_tables_with_sims)
        p_sim = compute_points_per_club(
            stats_sim, group_stats=group_stats_sims
        ) / nr_of_clubs if stats_sim  else 0

        points_for_clubs_real[club.get("name")] = p_real
        points_for_clubs_sim[club.get("name")] = p_real + p_sim

        points_for_country_real += p_real
        points_for_country_sim += p_sim

    return (
        points_for_country_real,
        points_for_clubs_real,
        points_for_country_sim,
        points_for_clubs_sim,
        logos_for_clubs
    )


@app.get("/league_tables", response_model=Tuple[Dict[str, List], Dict[str, List]])
def get_league_phases_tables():
    club_data = get_all_clubs_in_group_stage(DB_PATH)
    club_ids = [{'id': c[0], 'name': c[1], 'logo': c[3]} for c in club_data]
    id_to_name = {c['id']: c['name'] for c in club_ids}

    tournaments = { 'UCL': [], 'UEL': [], 'UECL': [] }
    tournaments_sims = { 'UCL': [], 'UEL': [], 'UECL': [] }

    def process_match_stats(matches, club_id):
        stats = {
            'win': 0, 'draw': 0, 'loss': 0, 'scored': 0, 'away_scored': 0,
            'conceded': 0, 'points': 0, 'away_wins': 0, 'history': []
        }
        
        for m in matches:
            h_id, a_id = m.get('home_club_id'), m.get('away_club_id')
            h_score, a_score = m.get('score_home_team'), m.get('score_away_team')
            is_home = (club_id == h_id)
            
            if h_score == a_score:
                res = 'D'
                stats['draw'] += 1
                stats['points'] += 1
            elif (is_home and h_score > a_score) or (not is_home and a_score > h_score):
                res = 'W'
                stats['win'] += 1
                if not is_home:
                    stats['away_wins'] += 1

                stats['points'] += 3
            else:
                res = 'L'
                stats['loss'] += 1

            stats['scored'] += h_score if is_home else a_score
            stats['conceded'] += a_score if is_home else h_score
            if not is_home:
                stats['away_scored'] += a_score
            
            match_str = f"{id_to_name[h_id]} {h_score}:{a_score} {id_to_name[a_id]}"
            stats['history'].append((res, match_str))
            
        return stats

    for club in club_ids:
        c_id = club['id']
        all_matches = get_matches_by_club(c_id)
        
        gs_matches = [m for m in all_matches if m.get('round') == 'GROUP_STANDINGS']
        if not gs_matches:
            continue
            
        real_matches = [m for m in gs_matches if not m.get('simulated')]
        tournament = gs_matches[0]['competition']

        for target_list, match_set in [(tournaments, real_matches), (tournaments_sims, gs_matches)]:
            s = process_match_stats(match_set, c_id)
            target_list[tournament].append({
                'club_id': c_id,
                'club_name': club['name'],
                'logo': club['logo'],
                'played': len(match_set),
                'win': s['win'],
                'away_wins': 0,
                'draw': s['draw'],
                'loss': s['loss'],
                'scored': s['scored'],
                'conceded': s['conceded'],
                'away_scored': 0,
                'points': s['points'],
                'matches_history': s['history']
            })

    def sort_table(table_dict):
        for t_name in table_dict:
            table_dict[t_name].sort(
                key=lambda x: (
                    x['points'], x['scored'] - x['conceded'], x['scored'], x['away_scored'], x['win'], x['away_wins']
                ), 
                reverse=True
            )

    sort_table(tournaments)
    sort_table(tournaments_sims)

    return tournaments, tournaments_sims


@app.get("/rankings", response_model=List[Dict])
def get_points_for_all_countries():
    def filter_league_tables(league_tables):
        return {
            competition_name: {
                club_res.get('club_id'): {
                    'pos': pos + 1,
                    'played': club_res.get('played')
                }
                for pos, club_res in enumerate(results)
            }
            for competition_name, results in league_tables.items()
        }

    countries_info = get_countries()
    country_code_to_logo = {
        info['abbrv']: info['logo_base64']
        for info in countries_info
    }

    league_tables, league_tables_with_sims = get_league_phases_tables()
    league_tables = filter_league_tables(league_tables)
    league_tables_with_sims = filter_league_tables(league_tables_with_sims)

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
            ) = get_points_for_country_curr_season(country_stats["name"], league_tables, league_tables_with_sims)
            
            country_stats["ratings"].append(round(curr_season_points_real, 3))
            country_stats["ratings_with_sim"].append(round(curr_season_points_real + curr_season_points_sim, 3))
            country_stats["clubs_points"] = clubs_points_real
            country_stats["clubs_points_with_sim"] = clubs_points_sim
            country_stats["clubs_logos"] = clubs_logos
            country_stats["logo"] = logo if logo else country_code_to_logo["POL"]

        return rankings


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