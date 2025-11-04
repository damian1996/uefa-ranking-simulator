from selenium import webdriver
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time

def create_firefox_driver(headless=True):
    options = Options()
    if headless:
        options.add_argument("--headless")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--width=1920")
    options.add_argument("--height=1080")

    driver = webdriver.Firefox(
        service=FirefoxService(GeckoDriverManager().install()),
        options=options
    )
    return driver

def scrape_premier_league_results():
    url = "https://www.flashscore.com/football/england/premier-league/"
    driver = create_firefox_driver(headless=True)
    driver.get(url)

    # Wait for matches to appear
    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.event__match"))
    )

    print("✅ Page loaded. Scrolling and collecting data...")

    seen_ids = set()
    matches_data = []

    last_height = 0
    scroll_round = 0

    while True:
        scroll_round += 1

        matches = driver.find_elements(By.CSS_SELECTOR, "div.event__match")
        print(f"🔍 Found {len(matches)} matches visible (scroll round {scroll_round})")

        for match in matches:
            try:
                match_id = match.get_attribute("id")
                print("Match ID", match_id)
                if match_id in seen_ids:
                    continue
                seen_ids.add(match_id)

                home_team = match.find_element(By.CSS_SELECTOR, ".event__participant--home").text
                away_team = match.find_element(By.CSS_SELECTOR, ".event__participant--away").text
                home_score = match.find_element(By.CSS_SELECTOR, ".event__score--home").text
                away_score = match.find_element(By.CSS_SELECTOR, ".event__score--away").text
                status = match.find_element(By.CSS_SELECTOR, ".event__stage--block").text if len(match.find_elements(By.CSS_SELECTOR, ".event__stage--block")) else "Finished"

                # Find date/round above it
                date_text = ""
                try:
                    parent = match.find_element(By.XPATH, "preceding-sibling::div[contains(@class,'event__round') or contains(@class,'event__day')][1]")
                    date_text = parent.text
                    print(date_text)
                except:
                    pass

                matches_data.append({
                    "Date": date_text,
                    "Home Team": home_team,
                    "Away Team": away_team,
                    "Home Score": home_score,
                    "Away Score": away_score,
                    "Status": status
                })
            except Exception:
                continue

        # Scroll further
        driver.execute_script("window.scrollBy(0, 2000);")
        time.sleep(2)

        new_height = driver.execute_script("return window.pageYOffset;")
        if new_height == last_height:  # no more scrolling possible
            break
        last_height = new_height

    driver.quit()

    df = pd.DataFrame(matches_data).drop_duplicates()
    df.to_csv("premier_league_results.csv", index=False, encoding="utf-8-sig")
    print(f"✅ Saved {len(df)} matches to premier_league_results.csv")


if __name__ == "__main__":
    scrape_premier_league_results()