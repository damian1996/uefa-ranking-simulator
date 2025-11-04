import requests
from bs4 import BeautifulSoup
# from playwright.sync_api import sync_playwright
from .api import *

# def download_clubs(url):
#     headers = {
#         "User-Agent": (
#             "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
#             "AppleWebKit/537.36 (KHTML, like Gecko) "
#             "Chrome/128.0.0.0 Safari/537.36"
#         ),
#         "Accept-Language": "en-US,en;q=0.9",
#         "Referer": "https://www.uefa.com/",
#     }

#     resp = requests.get(url)#, headers=headers)
#     resp.raise_for_status()
    
#     print(resp)
#     # soup = BeautifulSoup(resp.text, "html.parser")
#     # clubs = [a.get_text(strip=True) for a in soup.select("a[href*='/uefachampionsleague/clubs/']")]
#     # print(clubs)

# def download_clubs_playwright(url):
#     with sync_playwright() as p:
#         browser = p.chromium.launch(headless=True)
#         page = browser.new_page()
#         page.goto(url, wait_until="networkidle")
        
#         clubs = page.locator("a[href*='/uefachampionsleague/clubs/']").all_text_contents()
#         browser.close()
#         print(sorted(set(clubs)))


# def download_clubs_in_competitions():
#     competition_to_link = {
#         'UCL': 'https://www.uefa.com/uefachampionsleague/clubs/',
#         'UEL': 'https://www.uefa.com/uefaeuropaleague/clubs/',
#         'UECL': 'https://www.uefa.com/uefaconferenceleague/clubs/'
#     }

#     download_clubs(competition_to_link['UCL'])

if __name__ == '__main__':
    season_start, season_end = 2025, 2026
    prev_seasons_to_account = 4
    previous_seasons = [
        (season_start - (i + 1), season_end - (i + 1)) 
            for i in range(prev_seasons_to_account)
        ]

    matches = get_matches_by_competition("UECL", "PLAY_OFF")
    for m in matches:
        print(m)
        

# pobierz nazwy i kraje klubow
# zrob dict panstwo -> kluby
# zrob dict klub -> lista MatchResult
# wylicz punktacje dla kazdego klubu z osobna 