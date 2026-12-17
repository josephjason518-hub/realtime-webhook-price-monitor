import csv
import json
import os
import time
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

TARGETS_FILE = "targets.json"
HISTORY_CSV = "price_history.csv"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

def fetch_html(url: str) -> str:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def parse_price(raw_text: str) -> float:
    cleaned = "".join(ch for ch in raw_text if ch.isdigit() or ch == ".")
    return float(cleaned) if cleaned else 0.0

def send_discord_alert(webhook_url: str, name: str, url: str, old_price: float, new_price: float):
    payload = {
        "embeds": [
            {
                "title": f"Price Drop Alert: {name}",
                "url": url,
                "color": 3066993,
                "fields": [
                    {"name": "Previous Price", "value": f"${old_price:.2f}", "inline": True},
                    {"name": "New Price", "value": f"${new_price:.2f}", "inline": True},
                    {"name": "Savings", "value": f"${old_price - new_price:.2f}", "inline": True},
                ],
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        ]
    }
    data = json.dumps(payload).encode("utf-8")
    req = Request(
        webhook_url,
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
        method="POST",
    )
    with urlopen(req, timeout=10) as resp:
        resp.read()

def log_csv(name: str, url: str, price: float):
    file_exists = os.path.exists(HISTORY_CSV)
    with open(HISTORY_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp_utc", "product_name", "price", "url"])
        writer.writerow([datetime.now(timezone.utc).isoformat(), name, f"{price:.2f}", url])

def run_monitor(interval_seconds: int = 300):
    webhook_url = os.getenv("DISCORD_WEBHOOK_URL", "")
    last_seen = {}

    if not os.path.exists(TARGETS_FILE):
        sample = [
            {
                "name": "Sample Product",
                "url": "https://example.com",
                "css_selector": ".price",
                "target_price": 50.00,
            }
        ]
        with open(TARGETS_FILE, "w", encoding="utf-8") as f:
            json.dump(sample, f, indent=2)
        print(f"Created template {TARGETS_FILE}. Configure URLs and restart.")
        return

    while True:
        with open(TARGETS_FILE, "r", encoding="utf-8") as f:
            targets = json.load(f)

        for item in targets:
            name = item["name"]
            url = item["url"]
            selector = item["css_selector"]
            target_price = float(item["target_price"])

            try:
                html = fetch_html(url)
                soup = BeautifulSoup(html, "html.parser")
                node = soup.select_one(selector)
                if not node:
                    print(f"[WARN] Selector '{selector}' not found for {name}")
                    continue

                current_price = parse_price(node.get_text(strip=True))
                log_csv(name, url, current_price)
                previous_price = last_seen.get(url, target_price)

                if current_price > 0 and current_price < previous_price:
                    print(f"[ALERT] {name} dropped to ${current_price:.2f}")
                    if webhook_url:
                        send_discord_alert(webhook_url, name, url, previous_price, current_price)

                last_seen[url] = current_price
            except Exception as exc:
                print(f"[ERROR] Failed checking {name}: {exc}")

        time.sleep(interval_seconds)

if __name__ == "__main__":
    run_monitor()
