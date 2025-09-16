import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from urllib.parse import urlencode, urljoin

# -------------------------------
# CONFIG
# -------------------------------
BASE_URL = "https://www.linkedin.com/jobs/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) "
                  "Gecko/20100101 Firefox/117.0",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.google.com/",
}

# -------------------------------
# BUILD SEARCH URL
# -------------------------------
def build_search_url(query, location, start=0):
    params = {
        "keywords": query,
        "location": location,
        "start": start
    }
    return f"{BASE_URL}?{urlencode(params)}"

# -------------------------------
# FETCH PAGE HTML
# -------------------------------
def fetch_page(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        r.raise_for_status()
        return r.text
    except Exception as e:
        print(f"❌ Error fetching {url}: {e}")
        return None

# -------------------------------
# PARSE SEARCH RESULTS
# -------------------------------
def parse_search(html):
    soup = BeautifulSoup(html, "lxml")
    job_cards = soup.select("div.base-card")  # LinkedIn job cards
    jobs = []

    for card in job_cards:
        title = card.select_one("h3.base-search-card__title")
        company = card.select_one("h4.base-search-card__subtitle")
        location = card.select_one("span.job-search-card__location")
        date_posted = card.select_one("time")
        link_el = card.select_one("a.base-card__full-link")

        jobs.append({
            "title": title.text.strip() if title else None,
            "company": company.text.strip() if company else None,
            "location": location.text.strip() if location else None,
            "date_posted": date_posted.get("datetime") if date_posted else None,
            "url": link_el["href"] if link_el else None
        })
    return jobs

# -------------------------------
# MAIN SCRAPER
# -------------------------------
def scrape(query, location, pages=1):
    all_jobs = []
    for page in range(pages):
        start = page * 25  # LinkedIn shows ~25 jobs per page
        url = build_search_url(query, location, start)
        print(f"🔎 Fetching page {page+1}: {url}")
        html = fetch_page(url)
        if not html:
            continue
        jobs = parse_search(html)
        print(f"✅ Found {len(jobs)} jobs on page {page+1}")
        all_jobs.extend(jobs)
        time.sleep(random.uniform(2, 4))  # polite delay
    return all_jobs

# -------------------------------
# SAVE RESULTS
# -------------------------------
def save_results(jobs, filename="linkedin_jobs.xlsx"):
    df = pd.DataFrame(jobs)
    df.to_excel(filename, index=False)
    print(f"💾 Saved {len(df)} jobs to {filename}")

# -------------------------------
# RUN SCRIPT
# -------------------------------
if __name__ == "__main__":
    results = scrape(query="python developer", location="New York", pages=2)
    save_results(results, "linkedin_jobs.xlsx")
