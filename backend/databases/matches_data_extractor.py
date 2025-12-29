from argparse import ArgumentParser
import base64
import json
import requests

from typing import List

from .matches_db import (
    create_database, 
    insert_country, 
    insert_club, 
    insert_match, 
    insert_rounds, 
    fetch_all_matches,
    fetch_all_rounds,
    get_unfinished_matches
)
from ..uefa_downloader import fetch_match


def parse_args():
    parser = ArgumentParser()
    parser.add_argument("--mode", default='update', choices=['insert', 'update'])

    return parser.parse_args()


uefa_countries_dict = {
    "ALB": {"name": "Albania", "flag": "https://flagpedia.net/data/flags/w580/al.png"},
    "AND": {"name": "Andorra", "flag": "https://flagpedia.net/data/flags/w580/ad.png"},
    "ARM": {"name": "Armenia", "flag": "https://flagpedia.net/data/flags/w580/am.png"},
    "AUT": {"name": "Austria", "flag": "https://flagpedia.net/data/flags/w580/at.png"},
    "AZE": {"name": "Azerbaijan", "flag": "https://flagpedia.net/data/flags/w580/az.png"},
    "BLR": {"name": "Belarus", "flag": "https://flagpedia.net/data/flags/w580/by.png"},
    "BEL": {"name": "Belgium", "flag": "https://flagpedia.net/data/flags/w580/be.png"},
    "BIH": {"name": "Bosnia and Herzegovina", "flag": "https://flagpedia.net/data/flags/w580/ba.png"},
    "BUL": {"name": "Bulgaria", "flag": "https://flagpedia.net/data/flags/w580/bg.png"},
    "CRO": {"name": "Croatia", "flag": "https://flagpedia.net/data/flags/w580/hr.png"},
    "CYP": {"name": "Cyprus", "flag": "https://flagpedia.net/data/flags/w580/cy.png"},
    "CZE": {"name": "Czechia", "flag": "https://flagpedia.net/data/flags/w580/cz.png"},
    "DEN": {"name": "Denmark", "flag": "https://flagpedia.net/data/flags/w580/dk.png"},
    "ENG": {"name": "England", "flag": "https://flagpedia.net/data/flags/w580/gb-eng.png"},
    "EST": {"name": "Estonia", "flag": "https://flagpedia.net/data/flags/w580/ee.png"},
    "FRO": {"name": "Faroe Islands", "flag": "https://flagpedia.net/data/flags/w580/fo.png"},
    "FIN": {"name": "Finland", "flag": "https://flagpedia.net/data/flags/w580/fi.png"},
    "FRA": {"name": "France", "flag": "https://flagpedia.net/data/flags/w580/fr.png"},
    "GEO": {"name": "Georgia", "flag": "https://flagpedia.net/data/flags/w580/ge.png"},
    "GER": {"name": "Germany", "flag": "https://flagpedia.net/data/flags/w580/de.png"},
    "GIB": {"name": "Gibraltar", "flag": "https://flagpedia.net/data/flags/w580/gi.png"},
    "GRE": {"name": "Greece", "flag": "https://flagpedia.net/data/flags/w580/gr.png"},
    "HUN": {"name": "Hungary", "flag": "https://flagpedia.net/data/flags/w580/hu.png"},
    "ISL": {"name": "Iceland", "flag": "https://flagpedia.net/data/flags/w580/is.png"},
    "IRL": {"name": "Republic of Ireland", "flag": "https://flagpedia.net/data/flags/w580/ie.png"},
    "ISR": {"name": "Israel", "flag": "https://flagpedia.net/data/flags/w580/il.png"},
    "ITA": {"name": "Italy", "flag": "https://flagpedia.net/data/flags/w580/it.png"},
    "KAZ": {"name": "Kazakhstan", "flag": "https://flagpedia.net/data/flags/w580/kz.png"},
    "KOS": {"name": "Kosovo", "flag": "https://flagpedia.net/data/flags/w580/xk.png"},
    "LVA": {"name": "Latvia", "flag": "https://flagpedia.net/data/flags/w580/lv.png"},
    "LIE": {"name": "Liechtenstein", "flag": "https://flagpedia.net/data/flags/w580/li.png"},
    "LTU": {"name": "Lithuania", "flag": "https://flagpedia.net/data/flags/w580/lt.png"},
    "LUX": {"name": "Luxembourg", "flag": "https://flagpedia.net/data/flags/w580/lu.png"},
    "MLT": {"name": "Malta", "flag": "https://flagpedia.net/data/flags/w580/mt.png"},
    "MDA": {"name": "Moldova", "flag": "https://flagpedia.net/data/flags/w580/md.png"},
    "MNE": {"name": "Montenegro", "flag": "https://flagpedia.net/data/flags/w580/me.png"},
    "NED": {"name": "Netherlands", "flag": "https://flagpedia.net/data/flags/w580/nl.png"},
    "MKD": {"name": "North Macedonia", "flag": "https://flagpedia.net/data/flags/w580/mk.png"},
    "NIR": {"name": "Northern Ireland", "flag": "https://flagpedia.net/data/flags/w580/gb-nir.png"},
    "NOR": {"name": "Norway", "flag": "https://flagpedia.net/data/flags/w580/no.png"},
    "POL": {"name": "Poland", "flag": "https://flagpedia.net/data/flags/w580/pl.png"},
    "POR": {"name": "Portugal", "flag": "https://flagpedia.net/data/flags/w580/pt.png"},
    "ROU": {"name": "Romania", "flag": "https://flagpedia.net/data/flags/w580/ro.png"},
    "RUS": {"name": "Russia", "flag": "https://flagpedia.net/data/flags/w580/ru.png"},
    "SMR": {"name": "San Marino", "flag": "https://flagpedia.net/data/flags/w580/sm.png"},
    "SCO": {"name": "Scotland", "flag": "https://flagpedia.net/data/flags/w580/gb-sct.png"},
    "SRB": {"name": "Serbia", "flag": "https://flagpedia.net/data/flags/w580/rs.png"},
    "SVK": {"name": "Slovakia", "flag": "https://flagpedia.net/data/flags/w580/sk.png"},
    "SVN": {"name": "Slovenia", "flag": "https://flagpedia.net/data/flags/w580/si.png"},
    "ESP": {"name": "Spain", "flag": "https://flagpedia.net/data/flags/w580/es.png"},
    "SWE": {"name": "Sweden", "flag": "https://flagpedia.net/data/flags/w580/se.png"},
    "SUI": {"name": "Switzerland", "flag": "https://flagpedia.net/data/flags/w580/ch.png"},
    "TUR": {"name": "Türkiye", "flag": "https://flagpedia.net/data/flags/w580/tr.png"},
    "UKR": {"name": "Ukraine", "flag": "https://flagpedia.net/data/flags/w580/ua.png"},
    "WAL": {"name": "Wales", "flag": "https://flagpedia.net/data/flags/w580/gb-wls.png"},
}

def read_matches_json_file(path):
    matches = []
    with open(path, 'r') as f:
        data = json.load(f)
        for club, club_matches in data.items():
            matches.extend(club_matches)
    
    return matches

def download_image_as_base64(url):
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
        "origin": "https://www.uefa.com",
        "referer": "https://www.uefa.com/",
        "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()  # raise error if request fails
    image_bytes = response.content
    image_base64 = base64.b64encode(image_bytes).decode('utf-8')
    return image_base64

def parse_countries(data):
    unique_countries = {}
    
    for comp_data in data:
        for match in comp_data:
            away_country, home_country = match.get("away_country"), match.get("home_country")
            
            if not away_country in unique_countries.keys():
                away_logo_base64 = download_image_as_base64(uefa_countries_dict.get(away_country).get('flag'))
                unique_countries[away_country] = {
                    "logo_base64": away_logo_base64,
                    "name": uefa_countries_dict.get(away_country).get('name'),
                    "abbrv": away_country
                }

            if not home_country in unique_countries.keys():
                home_logo_base64 = download_image_as_base64(uefa_countries_dict.get(home_country).get('flag'))
                unique_countries[home_country] = {
                    "logo_base64": home_logo_base64,
                    "name": uefa_countries_dict.get(home_country).get('name'),
                    "abbrv": home_country
                }

    return unique_countries

def parse_clubs(data, countries_ids):
    unique_clubs = {}

    for comp_data in data:
        for match in comp_data:
            away_team, home_team = match.get("away_team"), match.get("home_team")

            if away_team not in unique_clubs.keys():
                country = match.get("away_country")
                try:
                    logo_base64 = download_image_as_base64(match.get("away_logo_url"))
                except:
                    print(f"Team {away_team} without logo!")
                    logo_base64 = None

                unique_clubs[away_team] = {
                    "name": away_team,
                    "country_id": countries_ids[country],
                    "logo_base64": logo_base64
                }
            
            if home_team not in unique_clubs.keys():
                country = match.get("home_country")
                try:
                    logo_base64 = download_image_as_base64(match.get("home_logo_url"))
                except:
                    print(f"Team {away_team} without logo!")
                    logo_base64 = None
                
                unique_clubs[home_team] = {
                    "name": home_team,
                    "country_id": countries_ids[country],
                    "logo_base64": logo_base64
                }

    return unique_clubs

def parse_matches(data, clubs_ids):
    unique_matches = {}
    for comp_data in data:
        for match in comp_data:
            idx = match.get("id")
            if idx not in unique_matches.keys():
                home_club_id = clubs_ids[match.get("home_team")]
                away_club_id = clubs_ids[match.get("away_team")]
                unique_matches[idx] = {
                    "id": idx,
                    "status": match.get("status"),
                    "date": match.get("date"),
                    "competition": match.get("competition"),
                    "phase": match.get("phase"),
                    "round": match.get("round"),
                    "score_home_team": match.get("score_home_team"),
                    "score_away_team": match.get("score_away_team"),
                    "home_club_id": home_club_id,
                    "away_club_id": away_club_id
                }

    return unique_matches

def save_countries_to_db(countries):
    countries_ids = {}
    for abbrv, data in countries.items():
        country_id = insert_country(
            data.get("abbrv"),
            data.get("name"),
            data.get("logo_base64")
        )
        countries_ids[abbrv] = country_id
    
    return countries_ids

def save_clubs_to_db(clubs):
    clubs_ids = {}
    for club_name, club_data in clubs.items():
        club_id = insert_club(
            club_data.get("name"),
            club_data.get("country_id"),
            club_data.get("logo_base64")
        )
        clubs_ids[club_name] = club_id
    
    return clubs_ids

def save_matches_to_db(matches):
    for match_id, match_data in matches.items():
        insert_match(match_data)

def update_matches():
    matches_to_update = get_unfinished_matches()
    for match_data in matches_to_update:
        updated_match = fetch_match(match_data[0])
        if updated_match.get('status') != 'FINISHED':
            continue

        match_data = {
            "id": match_data[0],
            "status": "FINISHED",
            "date": updated_match.get('date'),
            "competition": match_data[3],
            "phase": match_data[4],
            "round": match_data[5],
            "score_away_team": updated_match.get('score_away_team'),
            "score_home_team": updated_match.get('score_home_team'),
            "home_club_id": match_data[8],
            "away_club_id": match_data[9],
        }
        insert_match(match_data)
        print("Updated", match_data["id"])

def update_rounds(matches_data):
    roundsDB = [
        'FIRST_QUALIFYING',
        'SECOND_QUALIFYING',
        'THIRD_QUALIFYING',
        'PLAY_OFF',
        'GROUP_STANDINGS',
        'KO_PLAY_OFF',
        'ROUND16',
        'QUARTER',
        'SEMIFINAL',
        'FINAL'
    ]

    rounds_per_statuses = {round: {'MISSING'} for round in roundsDB}
    
    for match in matches_data:
        status = match[1]
        round = match[5]
        rounds_per_statuses[round].add(status)

    insert_rounds(rounds_per_statuses)
    
def get_rounds(mode: str) -> List[str]:
    '''
    Possible choices for mode are ['past', 'future']
    '''
    rounds_info = fetch_all_rounds()
    if mode == 'past':
        return [
            round_name for (round_name, status) in rounds_info
            if status in ['FINISHED', 'IN_PROGRESS']
        ]
    elif mode == 'future':
        return [
            round_name for (round_name, status) in rounds_info
            if status in ['IN_PROGRESS', 'UPCOMING', 'MISSING']
        ]


if __name__ == '__main__':
    args = parse_args()
    
    if args.mode == 'insert':
        create_database()
        competitions = {
            "UCL": "uefachampionsleague",
            "UEL": "uefaeuropaleague",
            "UECL": "uefaconferenceleague"
        }

        data = []
        
        for comp_abbrv, comp_full_name in competitions.items():
            matches_path = f"data/matches_{comp_full_name}.json"
            matches_data = read_matches_json_file(matches_path)
        
            for match in matches_data:
                match["competition"] = comp_abbrv
                # match["date"] = match["date"]

            data.append(matches_data)
        
        unique_countries = parse_countries(data)
        countries_ids = save_countries_to_db(unique_countries)
        unique_clubs = parse_clubs(data, countries_ids)
        clubs_ids = save_clubs_to_db(unique_clubs)
        unique_matches = parse_matches(data, clubs_ids)
        save_matches_to_db(unique_matches)
        matches = fetch_all_matches()
        update_rounds(matches)

        print("Databases successfully filled with values!")

    elif args.mode == 'update':
        # create_database()
        update_matches()
        matches = fetch_all_matches()
        update_rounds(matches)
        fetch_all_rounds()