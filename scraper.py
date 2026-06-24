import requests
import time
import logging
import json
from datetime import datetime
from bs4 import BeautifulSoup

# Configuration
BASE_URL = "https://gazettes.africa/gazettes/kenya"
KEYWORDS = ["land", "insolvency", "liquidation", "succession", "trademark"]
CHECK_INTERVAL = 86400  # 24 hours

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class KenyaGazetteScraper:
    def __init__(self, keywords):
        self.keywords = [k.lower() for k in keywords]
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_latest_gazettes(self):
        """Fetches the list of latest Kenya Gazette entries."""
        try:
            logging.info("Fetching latest gazettes...")
            response = self.session.get(BASE_URL)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            gazettes = []
            # Example selector based on common archive structures
            for item in soup.select('.gazette-item, .archive-item'):
                title_elem = item.select_one('.title, a')
                date_elem = item.select_one('.date, .meta')
                
                if title_elem and date_elem:
                    gazettes.append({
                        'title': title_elem.get_text(strip=True),
                        'url': title_elem['href'] if title_elem.has_attr('href') else None,
                        'date': date_elem.get_text(strip=True)
                    })
            return gazettes
        except Exception as e:
            logging.error(f"Error fetching gazettes: {e}")
            return []

    def scan_for_keywords(self, text):
        """Checks if any keywords exist in the text."""
        found = [kw for kw in self.keywords if kw in text.lower()]
        return found

    def process_gazette(self, gazette):
        """Extracts content or metadata from a specific gazette."""
        if not gazette['url']:
            return
        
        full_url = gazette['url'] if gazette['url'].startswith('http') else f"https://gazettes.africa{gazette['url']}"
        logging.info(f"Processing gazette: {gazette['title']}")
        
        # In a real scenario, we might download the PDF and use pdfminer
        # For this scraper, we scan the metadata and title provided on the listing page
        hits = self.scan_for_keywords(gazette['title'])
        if hits:
            self.notify(gazette, hits)

    def notify(self, gazette, hits):
        """Sends a notification about a keyword match."""
        message = {
            "alert": "Keyword Match Found",
            "gazette": gazette['title'],
            "keywords": hits,
            "link": gazette['url'],
            "timestamp": datetime.now().isoformat()
        }
        logging.info(f"MATCH FOUND: {json.dumps(message, indent=2)}")
        # Here you would integrate with Email, Telegram, or Slack API

    def run(self):
        """Main loop for the scraper."""
        logging.info("Kenya Gazette Scraper Started...")
        while True:
            gazettes = self.fetch_latest_gazettes()
            if not gazettes:
                logging.warning("No gazettes found in this cycle.")
            
            for gazette in gazettes[:10]:  # Check top 10 latest
                self.process_gazette(gazette)
            
            logging.info(f"Cycle complete. Sleeping for {CHECK_INTERVAL}s")
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    scraper = KenyaGazetteScraper(KEYWORDS)
    try:
        scraper.run()
    except KeyboardInterrupt:
        logging.info("Scraper stopped by user.")
