import requests
import csv
import json

url = "https://dataviz.theanalyst.com/opta-power-rankings/pr-reference.json"
# url = "https://theanalyst.com/articles/who-are-the-best-football-team-in-the-world-opta-power-rankings"

def fetch_ranking(url) -> str:
    headers = {
        "accept": "*/*",
        "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
        "origin": "https://theanalyst.com",
        "referer": "https://dataviz.theanalyst.com/opta-football-predictions/?ticker=true",
        "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    }
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()  # raise error if request fails
    return resp.content

def parse_rankings(json_str: str):
    org_ranking_data = json.loads(json_str)

    parsed_ranking_data = []
    for club_info in org_ranking_data:
        if club_info.get('rank') <= 3000:
            parsed_ranking_data.append({
                'club_name': club_info.get('contestantClubName'),
                'contestant_name': club_info.get('contestantName'),
                'contestant_code': club_info.get('contestantCode'),
                'rank': club_info.get('rank'),
                'currentRating': club_info.get('currentRating'),
                'optaId': club_info.get('optaId')
            })

    return parsed_ranking_data

def save_to_json(data, filename="data/opta_power_rankings.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f)

def main():
    json = fetch_ranking(url)
    rankings = parse_rankings(json)
    save_to_json(rankings)
    print(f"Saved {len(rankings)} rows to json")

if __name__ == "__main__":
    main()