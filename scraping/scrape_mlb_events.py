import csv
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

OUTPUT_FILE = "data/raw/events_raw.csv"

def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')  # Enable headless mode
    options.add_argument('--disable-gpu')  # Optional, recommended for Windows
    options.add_argument('--window-size=1920x1080')  # Optional, set window size
    options.add_argument("user-agent=Mozilla/5.0") # Add a simple browser-like user agent
    # Create the Chrome driver
    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()),
        options=options
    )

    return driver

def create_output_folder():
    os.makedirs("data/raw", exist_ok=True)
    # Building small set of AL and NL yearly pages
def build_year_urls():
    urls = []

    for year in range(2020, 2025):
        al_url = f"https://www.baseball-almanac.com/yearly/yr{year}a.shtml"
        nl_url = f"https://www.baseball-almanac.com/yearly/yr{year}n.shtml"

        urls.append((year, "AL", al_url))
        urls.append((year, "NL", nl_url))

    return urls

def scrape_events_from_page(driver, year, league, url):
    print(f"Scraping events: {year} {league}")

    events = []

    try:
        driver.get(url)
        time.sleep(2)

        # Getting all visible text from the page
        page_text = driver.find_element(By.TAG_NAME, "body").text

        # Stop before the player review section
        stop_markers = [
            f"{year} American League Player Review",
            f"{year} National League Player Review",
            f"{year} {league} Player Review",
            "Player Review",
            "Hitting Statistics League Leaders",
            "Pitching Statistics League Leaders",
            "Team Standings"
        ]

        review_text = page_text
        for marker in stop_markers:
            if marker in review_text:
                review_text = review_text.split(marker)[0]
                break

        # Section names we want to keep
        section_names = [
            "Off the field...",
            "In the American League...",
            "In the National League...",
            "Around the League..."
        ]

        # Lines we do not want in the events file
        skip_contains = [
            "Player Review",
            "Pitcher Review",
            "Team Standings",
            "Hitting Statistics League Leaders",
            "Pitching Statistics League Leaders",
            "Statistic Name",
            "Top 25",
            "History |",
            "All-Star Game |",
            "World Series",
            "Copyright",
            "Hosted by",
            "Today in Baseball History",
            "Where what happened yesterday",
            "is being preserved today."
        ]

        current_section = ""

        for line in review_text.splitlines():
            line = line.strip()

            if not line:
                continue
            # Save the current section name
            if line in section_names:
                current_section = line
                continue
            # skipping short lines
            if len(line) < 20:
                continue
            # Skip unwanted text
            should_skip = False
            for bad_text in skip_contains:
                if bad_text in line:
                    should_skip = True
                    break

            if should_skip:
                continue
            # Save event rows only after section heading is found
            if current_section:
                events.append([year, league, current_section, line])

    except Exception as e:
        print(f"Error scraping events for {year} {league}: {e}")

    return events

def save_events_csv(events):
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        # the header row
        writer.writerow(["Year", "League", "Section", "Event_Text"])
        # all event rows
        writer.writerows(events)

    print(f"Saved: {OUTPUT_FILE}")

def main():
    create_output_folder()
    # Create the Selenium driver
    driver = create_driver()

    all_events = []

    try:
        year_urls = build_year_urls()

        for year, league, url in year_urls:
            page_events = scrape_events_from_page(driver, year, league, url)
            all_events.extend(page_events)
            # Pause so the page has time to load
            time.sleep(2)

    finally:
        driver.quit()

    save_events_csv(all_events)

if __name__ == "__main__":
    main()