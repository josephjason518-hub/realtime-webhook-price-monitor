# Real-Time Webhook Price & Stock Monitor

An automated Python web scraper and price-drop tracker that monitors product pages on a configurable schedule, archives historical pricing to CSV, and dispatches instant Rich Embed alerts to Discord via Webhooks.

## Key Features
- **CSS-Selector Scraping Engine:** Extracts live pricing and availability data using `BeautifulSoup4` with browser-mimicking headers.
- **Instant Discord Rich Embed Alerts:** Triggers formatted webhook notifications whenever an item drops below a target threshold.
- **CSV Audit Trail (`price_history.csv`):** Appends UTC-timestamped snapshots for historical price analysis.
- **JSON Target Configuration (`targets.json`):** Easily monitor multiple storefronts without modifying source code.

## Setup & Usage
1. Install dependencies:
   ```bash
   pip install beautifulsoup4
