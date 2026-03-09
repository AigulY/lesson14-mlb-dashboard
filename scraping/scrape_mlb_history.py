import csv
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

START_URL = "https://www.baseball-almanac.com/yearly/yr1901a.shtml"
OUTPUT_FOLDER = "data/raw"

def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')  # Enable headless mode
    options.add_argument('--disable-gpu')  # Optional, recommended for Windows
    options.add_argument('--window-size=1920x1080')  # Optional, set window size
    options.add_argument("user-agent=Mozilla/5.0")  # Add browser-like user agent
    # Create the Chrome driver
    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()),
        options=options
    )
    return driver

def create_output_folder():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
# Store pairs like (metric name, metric link)
def get_metric_links(driver):
    metric_links = []

    driver.get(START_URL)
    # Pause so the page has time to load
    time.sleep(2)

    # Find the boxed tables on the page
    tables = driver.find_elements(By.CSS_SELECTOR, "div.ba-table table.boxed")

    if not tables:
        print("No tables found on the start page.")
        return metric_links

    # Use the first table for the stat links
    first_table = tables[0]

    # Get all links inside the stat cells
    stat_cells = first_table.find_elements(By.CSS_SELECTOR, "td.datacolBlue a")

    # Save the stat name and link
    for cell in stat_cells:
        metric_name = cell.text.strip()
        metric_url = cell.get_attribute("href")

        if metric_name and metric_url:
            metric_links.append((metric_name, metric_url))

    return metric_links

def scrape_table(driver, metric_name, url):
    print(f"Scraping: {metric_name}")

    data = []

    try:
        driver.get(url)
        time.sleep(2)

        # Find the boxed tables on the stat page
        tables = driver.find_elements(By.CSS_SELECTOR, "div.ba-table table.boxed")

        for table in tables:
            rows = table.find_elements(By.TAG_NAME, "tr")

            for row in rows:
                try:
                    cells = row.find_elements(By.TAG_NAME, "td")

                    if len(cells) == 8:
                        # American League
                        year_al = cells[0].text.strip()
                        player_al = cells[1].text.strip()
                        stat_al = cells[2].text.strip().split()[0]
                        team_al = cells[3].text.strip()

                        # National League
                        year_nl = cells[4].text.strip()
                        player_nl = cells[5].text.strip()
                        stat_nl = cells[6].text.strip().split()[0]
                        team_nl = cells[7].text.strip()

                        data.append([year_al, "AL", player_al, team_al, stat_al])
                        data.append([year_nl, "NL", player_nl, team_nl, stat_nl])

                except Exception as e:
                    print(f"Skipped a row in {metric_name}: {e}")

    except Exception as e:
        print(f"Error scraping {metric_name}: {e}")

    return data

def save_csv(metric_name, data):
    filename = metric_name.lower().replace(" ", "_") + "_raw.csv"
    file_path = os.path.join(OUTPUT_FOLDER, filename)

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        # the header row
        writer.writerow(["Year", "League", "Player", "Team", metric_name])
        # scraped rows
        writer.writerows(data)

    print(f"Saved: {file_path}")

def main():
    create_output_folder()
    driver = create_driver()

    try:
        metric_links = get_metric_links(driver)

        print("Metric links found:")
        for metric_name, metric_url in metric_links:
            print(metric_name, metric_url)
        # Scrape each metric page and save it to CSV
        for metric_name, metric_url in metric_links:
            data = scrape_table(driver, metric_name, metric_url)
            save_csv(metric_name, data)
            time.sleep(2)

    finally:
        driver.quit()

if __name__ == "__main__":
    main()