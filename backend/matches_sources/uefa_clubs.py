import asyncio
from playwright.async_api import async_playwright
import pandas as pd
import json

async def fetch_uefa_teams():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://www.uefa.com/uefachampionsleague/clubs/")
        await page.wait_for_selector(".teams-overview_group")  # Wait for groups to load
        # Extract teams by group
        teams = await page.evaluate("""
            () => {
                const groups = document.querySelectorAll('.teams-overview_group');
                let data = [];
                groups.forEach(group => {
                    const phase_name = group.querySelector('.teams-overview__label')?.textContent.trim();
                    const group_name = group.querySelector('.teams-overview_grouptitle-')?.textContent.trim();
                    group.querySelectorAll('.team.team-is-club').forEach(teamEl => {
                        const team_link = teamEl.querySelector('a')?.href || null;
                        const team_name = teamEl.querySelector('.team-name')?.textContent.trim() || null;
                        const logo = teamEl.querySelector('img')?.src || null;
                        const pk = teamEl.querySelector('pk-identifier');
                        const name = pk?.querySelector('span[slot="primary"]')?.textContent.trim() || null;
                        const country = pk?.querySelector('span[slot="secondary"]')?.textContent.trim() || null;
                        data.push({
                            phase: phase_name,
                            team: name,
                            country: country,
                            url: team_link,
                            logo: logo
                        });
                    });
                });
                return data;
            }
        """)

        await browser.close()
        return teams

async def fetch_team_matches(url):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        # await page.goto(url)        
        await page.goto(url, wait_until="domcontentloaded")

        # await page.wait_for_selector('.matches-list') 
        await page.wait_for_selector('.match-row, .matches-list', timeout=20000)
        
        matches = await page.evaluate("""
            () => {
                const matches = document.querySelectorAll('.matches-list'); 
                let data = [];
                matches.forEach(match => {
                    match.querySelectorAll('.matches').forEach(matchData => {
                        const team_name = teamEl.querySelector('.team-home-name')?.textContent.trim() || null;
                        data.push({
                            name: team_name,
                        });
                    });
                });                   
            }
        """)
        
        await browser.close()
        return matches

# async def fetch_team_matches(team_url):
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=True)
#         page = await browser.new_page()
#         await page.goto(team_url)
#         await page.wait_for_selector('.mu.js-pk-match-unit')

#         matches = await page.evaluate("""
#             () => {
#                 let data = [];
#                 // each match unit
#                 document.querySelectorAll('.mu.js-pk-match-unit').forEach(match => {
#                     const dateHeader = match.closest('.matches')?.previousElementSibling?.textContent.trim() || null;

#                     const link = match.querySelector('a.match-row_link')?.href || null;
#                     const shadowRoot = match.shadowRoot;
#                     const homeTeam = shadowRoot.querySelector('.pk-match-base__team--home .team-name')?.textContent.trim() || null;
#                     const awayTeam = match.querySelector('.match-row .away .team-name, .match-row .team-away')?.textContent.trim() || null;
#                     const score = match.querySelector('.match-row .match-score')?.textContent.trim() || null;
#                     const homeScore = match.querySelector('.home-score')?.textContent.trim() || null;
#                     const time = match.querySelector('time')?.textContent.trim() || null;
#                     const status = match.getAttribute('data-status') || null;

#                     data.push({
#                         date: dateHeader,
#                         home: homeTeam,
#                         away: awayTeam,
#                         score: homeScore,
#                         time: time,
#                         status: status,
#                         url: link
#                     });
#                 });
#                 return data;
#             }
#         """)

#         await browser.close()
#         return matches

# Run scraper
teams = asyncio.run(fetch_uefa_teams())
print(teams)

for team in teams:
    url = f'{team['url']}matches'
    print(url)
    matches = asyncio.run(fetch_team_matches(team['url']))
    print(type(matches))
    print(matches[0])
    break

# Save to CSV
df = pd.DataFrame(teams)
df.to_csv("uefa_champions_league_teams.csv", index=False)
print(f"✅ Scraped {len(df)} teams")
print(df.head())
