"""
Job Scraper — scrapes job listings from a public job board
and saves results to a CSV file.

Usage:
    python scraper.py --keyword "python developer" --location "remote" --max 20
"""

import csv
import time
import argparse
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager


# ── Browser setup ──────────────────────────────────────────────────────────────

def create_driver(headless: bool = True) -> webdriver.Chrome:
    """Create and return a configured Chrome WebDriver."""
    options = Options()

    if headless:
        options.add_argument("--headless")              # run without visible window

    options.add_argument("--no-sandbox")                # required in some environments
    options.add_argument("--disable-dev-shm-usage")     # prevents memory issues
    options.add_argument("--disable-blink-features=AutomationControlled")  # hide bot signals
    options.add_argument("--window-size=1920,1080")     # set window size for headless
    options.add_experimental_option("excludeSwitches", ["enable-automation"])  # hide automation bar
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )  # use a real browser user-agent to avoid bot detection

    service = Service(ChromeDriverManager().install())  # auto-download correct ChromeDriver
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(5)                           # wait up to 5s for elements globally

    return driver


# ── Scraping logic ─────────────────────────────────────────────────────────────

def scrape_jobs(keyword: str, location: str, max_jobs: int = 20, headless: bool = True) -> list[dict]:
    """
    Scrape job listings from indeed.com.

    Args:
        keyword:  job title or skill to search for  e.g. "python developer"
        location: city or "remote"                  e.g. "remote"
        max_jobs: maximum number of jobs to collect
        headless: run browser invisibly if True

    Returns:
        list of dicts, each containing one job's data
    """
    driver = create_driver(headless)
    wait   = WebDriverWait(driver, 10)   # explicit wait — up to 10s per condition
    jobs   = []                          # list to store scraped job dicts

    try:
        # ── Navigate to Indeed ────────────────────────────────────────────────
        print(f"\n🔍 Searching for '{keyword}' in '{location}'...")
        driver.get("https://www.indeed.com")
        time.sleep(2)                    # brief pause to avoid triggering bot detection

        # ── Fill in the search form ───────────────────────────────────────────
        try:
            # find the "What" field and type the job keyword
            what_field = wait.until(EC.presence_of_element_located((By.ID, "text-input-what")))
            what_field.clear()
            what_field.send_keys(keyword)

            # find the "Where" field and type the location
            where_field = driver.find_element(By.ID, "text-input-where")
            where_field.clear()
            where_field.send_keys(location)
            where_field.send_keys(Keys.RETURN)   # press Enter to search

        except TimeoutException:
            # fallback: build the search URL directly if form not found
            formatted_keyword  = keyword.replace(" ", "+")
            formatted_location = location.replace(" ", "+")
            url = f"https://www.indeed.com/jobs?q={formatted_keyword}&l={formatted_location}"
            driver.get(url)

        time.sleep(3)   # wait for results page to load

        # ── Collect jobs across multiple pages ────────────────────────────────
        page = 1
        while len(jobs) < max_jobs:
            print(f"  📄 Scraping page {page}...")

            # find all job cards on current page
            job_cards = driver.find_elements(By.CSS_SELECTOR, "[data-jk]")

            if not job_cards:
                print("  ⚠️  No job cards found on this page.")
                break

            # ── Extract data from each card ───────────────────────────────────
            for card in job_cards:
                if len(jobs) >= max_jobs:
                    break

                try:
                    # job title
                    title = card.find_element(
                        By.CSS_SELECTOR, "[data-testid='jobTitle'] span"
                    ).text.strip()
                except NoSuchElementException:
                    title = "N/A"

                try:
                    # company name
                    company = card.find_element(
                        By.CSS_SELECTOR, "[data-testid='company-name']"
                    ).text.strip()
                except NoSuchElementException:
                    company = "N/A"

                try:
                    # job location
                    job_location = card.find_element(
                        By.CSS_SELECTOR, "[data-testid='text-location']"
                    ).text.strip()
                except NoSuchElementException:
                    job_location = "N/A"

                try:
                    # salary if listed
                    salary = card.find_element(
                        By.CSS_SELECTOR, "[data-testid='attribute_snippet_testid']"
                    ).text.strip()
                except NoSuchElementException:
                    salary = "Not listed"

                try:
                    # job URL — build from the data-jk attribute (job key)
                    job_key = card.get_attribute("data-jk")
                    job_url = f"https://www.indeed.com/viewjob?jk={job_key}"
                except NoSuchElementException:
                    job_url = "N/A"

                # only add if we got at least a title
                if title != "N/A":
                    jobs.append({
                        "title":    title,
                        "company":  company,
                        "location": job_location,
                        "salary":   salary,
                        "url":      job_url,
                        "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    })
                    print(f"  ✅ [{len(jobs)}] {title} — {company}")

            # ── Go to next page ───────────────────────────────────────────────
            try:
                next_btn = driver.find_element(By.CSS_SELECTOR, "[data-testid='pagination-page-next']")
                next_btn.click()            # click the Next button
                time.sleep(3)              # wait for next page to load
                page += 1
            except NoSuchElementException:
                print("  ✅ No more pages.")
                break                      # no next button — we've hit the last page

    finally:
        driver.quit()   # always close the browser, even if an error occurred

    return jobs


# ── Saving results ─────────────────────────────────────────────────────────────

def save_to_csv(jobs: list[dict], filename: str) -> None:
    """Save list of job dicts to a CSV file."""
    if not jobs:
        print("⚠️  No jobs to save.")
        return

    fieldnames = ["title", "company", "location", "salary", "url", "scraped_at"]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)   # write dicts as rows
        writer.writeheader()                                 # write column headers
        writer.writerows(jobs)                               # write all job rows

    print(f"\n💾 Saved {len(jobs)} jobs to '{filename}'")


# ── CLI entry point ────────────────────────────────────────────────────────────

def main():
    # set up command-line arguments so the script is flexible
    parser = argparse.ArgumentParser(description="Scrape job listings from Indeed")

    parser.add_argument("--keyword",  default="python developer", help="Job title or skill")
    parser.add_argument("--location", default="remote",           help="City or 'remote'")
    parser.add_argument("--max",      type=int, default=20,       help="Max jobs to scrape")
    parser.add_argument("--headless", action="store_true",        help="Run browser headlessly")
    parser.add_argument("--output",   default="",                 help="Output CSV filename")

    args = parser.parse_args()

    # build output filename from keyword + timestamp if not specified
    if not args.output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_keyword = args.keyword.replace(" ", "_")
        args.output = f"jobs_{safe_keyword}_{timestamp}.csv"

    # run the scraper
    jobs = scrape_jobs(
        keyword=args.keyword,
        location=args.location,
        max_jobs=args.max,
        headless=args.headless,
    )

    # save results
    save_to_csv(jobs, args.output)

    # print summary
    print(f"\n📊 Summary:")
    print(f"   Keyword:  {args.keyword}")
    print(f"   Location: {args.location}")
    print(f"   Jobs found: {len(jobs)}")
    print(f"   Output: {args.output}")


if __name__ == "__main__":
    main()
