import json
from argparse import ArgumentParser
from difflib import get_close_matches
from typing import Dict, List
from .power_rankings_db import create_database, insert_clubs_ratings
from ..main import get_clubs

def parse_args():
    parser = ArgumentParser()
    parser.add_argument("--mode", default='update', choices=['insert', 'update'])

    return parser.parse_args()

def load_json_data(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

exceptions_mapping_tf_to_db = {
    'ac-florenz': 'Fiorentina',
    'fc-paris-saint-germain': 'Paris',
    'ajax-amsterdam': 'Ajax',
    'inter-mailand': 'Inter',
    'psv-eindhoven': 'PSV',
    'royale-union-saint-gilloise': 'Union SG',
    'ssc-neapel': 'Napoli',
    'as-rom': 'Roma',
    'real-betis-sevilla': 'Real Betis',
    'maccabi-tel-aviv': 'M. Tel-Aviv',
    'roter-stern-belgrad': 'Crvena Zvezda',
    'ogc-nizza': 'Nice',
    'gnk-dinamo-zagreb': 'GNK Dinamo',
    'paok-thessaloniki': 'PAOK',
    'olympique-lyon': 'Lyon',
    'malmo-ff': 'Malmö',
    'fcsb': 'FCSB',
    'losc-lille': 'Lille',
    'aek-athen': 'AEK Athens',
    'sk-rapid-wien': 'SK Rapid',
    'fc-noah-erewan': 'Noah',
    'universitatea-craiova': 'U. Craiova',
    'fc-drita-gjilan': 'Drita',
    'kuopion-palloseura': 'KuPS Kuopio',
    'rakow-czestochowa': 'Raków',
    'aek-larnaka': 'AEK Larnaca',
    'lincoln-red-imps-fc': 'L. Red Imps'
}

exceptions_mapping_db_to_opta = {
    'Man City': 'Manchester City',
    'Olympiacos': 'Olympiakos Piraeus',
    'PSG': 'Paris Saint-Germain',
    'Copenhagen': 'K\u00f8benhavn',
    'Inter': 'Internazionale',
    'Frankfurt': 'Eintracht Frankfurt',
    'Atleti': 'Atl\u00e9tico de Madrid',
    'Newcastle': 'Newcastle United',
    'Union SG': 'Union Saint-Gilloise',
    'Marseille': 'Olympique Marseille',
    'Braga': 'Sporting Braga',
    'GNK Dinamo': 'Dinamo Zagreb',
    'Lyon': 'Olympique Lyonnais',
    'U. Craiova': 'Universitatea Craiova',
    'Raków': 'Rak\u00f3w Cz\u0119stochowa',
    'AZ Alkmaar': 'AZ',
    'Shakhtar': 'Shakhtar Donetsk',
}

def extract_power_rankings_data(
    opta_data_path='data/opta_power_rankings.json',
    transfermarkt_data_path='data/transfermarkt_valuations.json'
) -> List[Dict]:
    clubs_names = [club_info.get('name') for club_info in get_clubs()]
    tf_data = load_json_data(transfermarkt_data_path)

    for tf_club_info in tf_data:
        team_name = tf_club_info.get('team_name')
        out = get_close_matches(team_name, clubs_names, cutoff=0.2)
        try:
            if exceptions_mapping_tf_to_db.get(team_name, None):
                tf_club_info['org_team_name'] = exceptions_mapping_tf_to_db.get(team_name)
            else:
                tf_club_info['org_team_name'] = out[0]
        except Exception as e:
            print('Not found any club in database', e)

    opta_data = load_json_data(opta_data_path)
    opta_clubs_names = [opta_club_info.get('contestant_name') for opta_club_info in opta_data]
    
    power_rankings_info = []

    for tf_club_info in tf_data:
        team_name = tf_club_info.get('org_team_name')
        if team_name in exceptions_mapping_db_to_opta:
            opta_contestant_name = exceptions_mapping_db_to_opta[team_name]
        else:
            opta_contestant_name = get_close_matches(team_name, opta_clubs_names, cutoff=0.2)[0]
        
        power_rankings_info.append({
            'db_name': tf_club_info['org_team_name'],
            'tf_name': tf_club_info['team_name'],
            'tf_value': tf_club_info['market_valuation'],
            'opta_name': opta_contestant_name,
            'opta_rank': min([opta_club_info["rank"] for opta_club_info in opta_data if opta_club_info['contestant_name'] == opta_contestant_name])
        })

    return power_rankings_info

if __name__ == '__main__':
    args = parse_args()

    if args.mode == 'insert':
        create_database()
        power_rankings_data = extract_power_rankings_data()
        insert_clubs_ratings(power_rankings_data)
    elif args.mode == 'update':
        pass