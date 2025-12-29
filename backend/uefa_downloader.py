
#!/usr/bin/env python3

import json
import sys
import re
from typing import Optional
import requests
from bs4 import BeautifulSoup, Tag, NavigableString
from datetime import datetime

USER_AGENT = "insomnia/2023.3.0"

TEAMS_PAGES = {
    # "uefachampionsleague": "https://www.uefa.com/uefachampionsleague/clubs/",
    # "uefaeuropaleague": "https://www.uefa.com/uefaeuropaleague/clubs/"
    "uefaconferenceleague": "https://www.uefa.com/uefaconferenceleague/clubs/"
}

def fetch_html(url: str, timeout: int = 10) -> Optional[str]:
    """Fetch HTML from url. Returns HTML text or None on failure."""
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html"}
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()  # raise HTTPError for bad HTTP status
        content_type = resp.headers.get("Content-Type", "")
        if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
            print(f"[warning] content-type not html: {content_type}")
        return resp.text
    except requests.RequestException as e:
        print(f"[error] Request failed: {e}")
        return None


def parse_html(html: str) -> BeautifulSoup:
    """Return a BeautifulSoup object using lxml if available."""
    return BeautifulSoup(html, "lxml")


def fetch_teams(teams_page_url):
    print(f"Fetching teams page {teams_page_url} ...")
    html = fetch_html(teams_page_url)
    if not html:
        print("Failed to fetch teams page.")
        sys.exit(2)
    
    soup = parse_html(html)

    wrappers = soup.find_all("div", class_="teams-overview_teams-wrapper")
    clubs = []
    countries = []
    for wrapper in wrappers:
        if wrapper:
            # Loop through all team divs inside it
            team_divs = wrapper.find_all("div", class_="team")
            for team in team_divs:
                link_tag = team.find("a", href=True, title=True)
                if link_tag:
                    country_code_span = link_tag.find("span", class_="team-name__country-code")

                    if country_code_span:
                        country_code = country_code_span.text.strip("()")
                    countries.append(country_code)
                    clubs.append({
                        "name": link_tag["title"].strip(),
                        "url": link_tag["href"].strip(),
                        "country": country_code
                    })

    print(set(countries))
    return clubs

def fetch_matches(url: str):
    print(f"Fetching matches: {url}")
    html = fetch_html(url)

    if not html:
        print("Failed to fetch matches")
        sys.exit(2)
    
    soup = parse_html(html)

    matches = []

    for div in soup.find_all("div", class_="matches"):
        a_tag = div.find("a", href=True)
        if not a_tag:
            continue
        
        # Try to extract ID from href first
        href = a_tag["href"]
        match = re.search(r"/match/(\d+)", href)
        if match:
            match_id = match.group(1)
        else:
            # fallback: try aria-label
            aria = a_tag.get("aria-label", "")
            match = re.match(r"(\d+)", aria)
            match_id = match.group(1) if match else None

        if match_id:
            matches.append(match_id)

    return matches

def fetch_json(url):
    """Make an HTTP GET request and return the parsed JSON."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/127.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.uefa.com/",
        "Origin": "https://www.uefa.com",
        "Connection": "keep-alive",
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # raise error for bad status
        data = response.json()  # parse JSON directly
        return data
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        return None
    except ValueError:
        print("Response was not valid JSON.")
        return None

def pretty_print_date(iso_string: str):
    dt = datetime.strptime(iso_string, "%Y-%m-%dT%H:%M:%SZ")
    pretty = dt.strftime("%A, %d %B %Y, %H:%M UTC")
    return pretty

def fetch_match(id: str):
    URL = f"https://match.uefa.com/v5/matches?matchId={id}"
    print(f"Fetching match {id}")

    json = fetch_json(URL)

    if not json:
        print(f"Failed to fetch match {id}")
        sys.exit(2)
        
    status = json[0].get("status")
    away_team = json[0].get("awayTeam").get("internationalName")
    home_team = json[0].get("homeTeam").get("internationalName")
    date = json[0].get("kickOffTime").get("dateTime")
    away_logo_url = json[0].get("awayTeam").get("mediumLogoUrl")
    away_country_logo_url = json[0].get("awayTeam").get("associationLogoUrl")
    home_logo_url = json[0].get("homeTeam").get("mediumLogoUrl")
    home_country_logo_url = json[0].get("homeTeam").get("associationLogoUrl")
    phase = json[0].get("round").get("phase")
    round = json[0].get("round").get("metaData").get("type")
    
    
    if status == "FINISHED":
        score_away_team = json[0].get("score").get("total").get("away")
        score_home_team = json[0].get("score").get("total").get("home")
        # print(f"score: {score_home_team} : {score_away_team}")
    else:
        score_away_team, score_home_team = None, None
    
    return {
        "id": id,
        "status": status,
        "away_team": away_team,
        "home_team": home_team,
        "date": date,
        "phase": phase,
        "round": round,
        "score_away_team": score_away_team,
        "score_home_team": score_home_team,
        "away_logo_url": away_logo_url,
        "away_country_logo_url": away_country_logo_url,
        "away_country": away_country_logo_url.split("/")[-1].split(".")[0],
        "home_logo_url": home_logo_url,
        "home_country_logo_url": home_country_logo_url,
        "home_country": home_country_logo_url.split("/")[-1].split(".")[0]
    }

def save_to_json_file(path, data):
    with open(path, 'w') as fout:
        json.dump(data, fout)


def main():
    for tournament_name, teams_page_url in TEAMS_PAGES.items():
        clubs = fetch_teams(teams_page_url)
        save_to_json_file(f"data/teams_{tournament_name}.json", clubs)

        matches_per_clubs = {}

        for club in clubs:
            print(f'https://www.uefa.com{club["url"]}')
            matches_ids = fetch_matches(f'https://www.uefa.com{club["url"]}matches')

            club_matches_data = []
            for match in matches_ids:
                club_matches_data.append(fetch_match(match))
        
            matches_per_clubs[club["url"]] = club_matches_data
        
        save_to_json_file(f"data/matches_{tournament_name}.json", matches_per_clubs)


if __name__ == "__main__":
    main()