#!/usr/bin/env python3
# bot.py - Crypto price X/Twitter bot

import os
import time
import requests
from datetime import datetime
from dotenv import load_dotenv
import tweepy

# ---------------------------
# Load environment variables
# ---------------------------
load_dotenv()

CONSUMER_KEY = os.getenv("CONSUMER_KEY")
CONSUMER_SECRET = os.getenv("CONSUMER_SECRET")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
ACCESS_TOKEN_SECRET = os.getenv("ACCESS_TOKEN_SECRET")
BEARER_TOKEN = os.getenv("BEARER_TOKEN")
FIAT = os.getenv("FIAT", "usd")

if not all([CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET]):
    print("[ERROR] Missing Twitter credentials in environment variables.")
    exit(1)

# ---------------------------
# Setup Tweepy client
# ---------------------------
client = tweepy.Client(
    consumer_key=CONSUMER_KEY,
    consumer_secret=CONSUMER_SECRET,
    access_token=ACCESS_TOKEN,
    access_token_secret=ACCESS_TOKEN_SECRET,
    bearer_token=BEARER_TOKEN,
)

# ---------------------------
# Settings
# ---------------------------
POST_INTERVAL = 300  # seconds (5 minutes)
CRYPTO_LIST = ["bitcoin", "ethereum", "binancecoin"]

# store previous prices to calculate direction
previous_prices = {}

# ---------------------------
# Helper functions
# ---------------------------
def fetch_prices():
    url = f"https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": ",".join(CRYPTO_LIST),
        "vs_currencies": FIAT,
        "include_24hr_change": "true",
    }
    resp = requests.get(url, params=params)
    if resp.status_code == 200:
        return resp.json()
    else:
        print(f"[ERROR] Failed to fetch prices: {resp.status_code}")
        return None

def format_price(name, data):
    price = data.get(FIAT)
    change = data.get(f"{FIAT}_24h_change", 0.0)
    prev = previous_prices.get(name, price)
    arrow = "➡️"
    if price > prev:
        arrow = "📈"
    elif price < prev:
        arrow = "📉"
    previous_prices[name] = price
    if price is None:
        return f"{name.upper()}: price N/A {arrow}"
    return f"{name.upper()}: ${price:,.2f} {arrow} {change:+.2f}%"

def post_to_x(text):
    try:
        resp = client.create_tweet(text=text, user_auth=True)
        print(f"[{datetime.now()}] Tweeted:\n{text}")
    except tweepy.TooManyRequests:
        print("[ERROR] Rate limit exceeded. Sleeping 10 minutes...")
        time.sleep(600)
    except Exception as e:
        print(f"[ERROR] {e}")

# ---------------------------
# Main loop
# ---------------------------
def main():
    print(f"Crypto bot started. Posting every {POST_INTERVAL//60} minutes...")
    while True:
        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
        prices = fetch_prices()
        if prices:
            tweet_lines = [f"Crypto prices ({FIAT.upper()}) — {now}"]
            for coin in CRYPTO_LIST:
                data = prices.get(coin, {})
                tweet_lines.append(format_price(coin, data))
            tweet_lines.append("#Crypto #BTC #ETH #BNB")
            tweet_text = "\n".join(tweet_lines)
            post_to_x(tweet_text)
        time.sleep(POST_INTERVAL)

if __name__ == "__main__":
    main()
