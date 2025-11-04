import json
import requests
import pandas as pd
from bs4 import BeautifulSoup

def format_market_value(value):
    """Convert numeric value to a string like 730.2m or 4.32m."""
    num = float(value)

    if num >= 1e9:
        return f"{num/1e9:.2f}b".rstrip('0').rstrip('.')
    elif num >= 1e6:
        return f"{num/1e6:.2f}m".rstrip('0').rstrip('.')
    elif num >= 1e3:
        return f"{num/1e3:.2f}k".rstrip('0').rstrip('.')
    else:
        return str(int(num)) if num.is_integer() else str(num)
    
def sum_player_values(values):
    converted_values = []
    for value in values:
        value = value.replace("\xa0\xa0", "")
        if value == '-':
            converted_values.append(0.0)
        elif value.lower().endswith("k"):
            converted_values.append(int(value.replace("€", "").replace("k", "")) * 1000.0)
        elif value.lower().endswith("m"):
            converted_values.append(float(value.replace("€", "").replace("m", "")) * 1000000.0)
    
    return format_market_value(sum(converted_values))

def get_team_market_valuation(team_url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/47.0.2526.106 Safari/537.36'
    }
    page_tree = requests.get(team_url, headers=headers)
    page_soup = BeautifulSoup(page_tree.content, 'html.parser')

    values = page_soup.find_all("td", {"class": "rechts hauptlink"})
    values = [values[i].text for i in range(0, len(values))]
    team_market_value = sum_player_values(values)
    return team_market_value

def get_all_teams_tf_urls(ranking_url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/47.0.2526.106 Safari/537.36'
    }
    page_tree = requests.get(ranking_url, headers=headers)
    page_soup = BeautifulSoup(page_tree.content, 'html.parser')
    values = page_soup.find_all("td", {"class": "no-border-links hauptlink"})
    values = [values[i].find("a")["href"] for i in range(0, len(values))]
    values = [f'https://www.transfermarkt.com{v.split("/saison_id")[0]}' for v in values if 'startseite' in v]
    return values

def save_to_json(data, filename="data/transfermarkt_valuations.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f)

if __name__ == '__main__':
    link = 'https://www.transfermarkt.com/uefa-champions-league/gesamtspielplan/pokalwettbewerb/CL/saison_id/2025'
    all_championsleague_teams_urls = list(set(get_all_teams_tf_urls(link)))
    link = 'https://www.transfermarkt.com/europa-league/gesamtspielplan/pokalwettbewerb/EL/saison_id/2025'
    all_europaleague_teams_urls = list(set(get_all_teams_tf_urls(link)))
    link = 'https://www.transfermarkt.com/uefa-europa-conference-league/gesamtspielplan/pokalwettbewerb/UCOL/saison_id/2025'
    all_conferenceleague_teams_urls = list(set(get_all_teams_tf_urls(link)))

    all_teams_urls = []
    all_teams_urls.extend(all_championsleague_teams_urls)
    all_teams_urls.extend(all_europaleague_teams_urls)
    all_teams_urls.extend(all_conferenceleague_teams_urls)

    json_data = []
    for team_url in all_teams_urls:
        market_val = get_team_market_valuation(team_url)
        json_data.append({
            'team_url': team_url,
            'team_name': team_url.split('/')[3],
            'market_valuation': market_val
        })

    save_to_json(json_data)
