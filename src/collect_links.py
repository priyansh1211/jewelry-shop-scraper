"""Stage 1: collect Google Maps listing links for every search.

Reads config/cities.json and config/search_terms.json.
Writes outputs/all_links.json, and resumes from it after a crash.

Run from the repo root:  python main.py collect
"""
import json
import time
from pathlib import Path

from bs4 import BeautifulSoup
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from src.utils import create_driver

# ── Paths: built from this file's location, so they work from any folder ─────
ROOT = Path(__file__).resolve().parent.parent
CITIES_FILE = ROOT / "config" / "cities.json"
TERMS_FILE = ROOT / "config" / "search_terms.json"
LINKS_FILE = ROOT / "outputs" / "all_links.json"

# ── Settings ─────────────────────────────────────────────────────────────────
SCROLLS_PER_SEARCH = 15
SCROLL_PIXELS = 1500
SCROLL_PAUSE_SECONDS = 1.5
PANEL_WAIT_SECONDS = 10
CITIES_PER_CHECKPOINT = 35
COOLDOWN_SECONDS = 90


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_searches(cities, terms):
    """Return one search per city and term, e.g. 'jeweler in Austin USA'."""
    return [f"{term} in {city} USA" for city in cities for term in terms]


def load_links(path):
    """Return the links saved by an earlier run, or an empty list."""
    if path.exists():
        links = load_json(path)
        print(f"Resuming — loaded {len(links)} existing links")
        return links
    print("Starting fresh")
    return []


def save_links(links, path):
    """Write the links to disk, creating the outputs folder if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(links, f)


def collect_from_search(driver, search):
    """Open one Maps search, scroll its results panel, and return the listing URLs on the page."""
    url = f"https://www.google.com/maps/search/{search.replace(' ', '+')}?gl=us&hl=en"
    driver.get(url)

    try:
        panel = WebDriverWait(driver, PANEL_WAIT_SECONDS).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="feed"]'))
        )
        for _ in range(SCROLLS_PER_SEARCH):
            driver.execute_script(f"arguments[0].scrollTop += {SCROLL_PIXELS}", panel)
            time.sleep(SCROLL_PAUSE_SECONDS)
    except TimeoutException:
        print("  Results panel not found, reading the page as it is")

    soup = BeautifulSoup(driver.page_source, "html.parser")
    found = []
    for a in soup.find_all("a", href=lambda h: h and "/maps/place/" in h):
        href = a.get("href")
        found.append(href if href.startswith("http") else "https://www.google.com" + href)
    return found


def run():
    """Run every search, keep unique links, checkpoint and cool down every few cities."""
    cities = load_json(CITIES_FILE)
    terms = load_json(TERMS_FILE)
    searches = build_searches(cities, terms)
    print(f"Total searches to run: {len(searches)}")

    all_links = load_links(LINKS_FILE)
    seen = set(all_links)
    searches_per_checkpoint = CITIES_PER_CHECKPOINT * len(terms)

    driver = create_driver()
    try:
        for idx, search in enumerate(searches):
            print(f"\n[{idx + 1}/{len(searches)}] {search}")

            new_this_search = 0
            for link in collect_from_search(driver, search):
                if link not in seen:
                    seen.add(link)
                    all_links.append(link)
                    new_this_search += 1
            print(f"  New: {new_this_search} | Total unique: {len(all_links)}")

            if (idx + 1) % searches_per_checkpoint == 0:
                save_links(all_links, LINKS_FILE)
                city_number = (idx + 1) // len(terms)
                print(f"\nCheckpoint at city {city_number} | {len(all_links)} links saved")
                print(f"Cooling down {COOLDOWN_SECONDS} seconds...")
                time.sleep(COOLDOWN_SECONDS)
    finally:
        # Runs even after a crash or Ctrl+C, so no links are lost and Chrome closes.
        save_links(all_links, LINKS_FILE)
        driver.quit()

    print(f"\nDone! {len(all_links)} unique links saved to {LINKS_FILE}")


if __name__ == "__main__":
    run()
