import requests
import sys
import argparse

#!/usr/bin/env python3
# yahoo_trending.py
# Fetch top trending stocks from finance.yahoo.com and print symbol, name, price and change.


HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; yahoo-trending-script/1.0)"
}

def fetch_trending_symbols(region="US", count=10):
    # Try Yahoo's trending JSON endpoint
    url = f"https://query2.finance.yahoo.com/v1/finance/trending/{region}?formatted=false&count={count}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    # The JSON structure can vary; attempt to locate quotes
    quotes = []
    finance = data.get("finance") or {}
    results = finance.get("result") or []
    if results:
        quotes = results[0].get("quotes") or []
    # Fallback: older shape
    if not quotes:
        quotes = data.get("quotes") or []
    symbols = [q.get("symbol") for q in quotes if q.get("symbol")]
    return symbols[:count]

def fetch_quote_details(symbols):
    if not symbols:
        return []
    syms = ",".join(symbols)
    url = "https://query1.finance.yahoo.com/v7/finance/quote"
    resp = requests.get(url, params={"symbols": syms}, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("quoteResponse", {}).get("result", [])
    out = []
    for r in results:
        out.append({
            "symbol": r.get("symbol"),
            "name": r.get("shortName") or r.get("longName") or "",
            "price": r.get("regularMarketPrice"),
            "change": r.get("regularMarketChange"),
            "changePercent": r.get("regularMarketChangePercent"),
            "marketState": r.get("marketState"),
        })
    # Preserve requested order
    symbol_index = {s: i for i, s in enumerate(symbols)}
    out.sort(key=lambda x: symbol_index.get(x["symbol"], 999))
    return out

def main(count=10):
    try:
        symbols = fetch_trending_symbols(count=count)
    except Exception as e:
        print("Failed to fetch trending symbols:", e, file=sys.stderr)
        return 1
    if not symbols:
        print("No trending symbols found.", file=sys.stderr)
        return 1
    try:
        details = fetch_quote_details(symbols)
    except Exception as e:
        print("Failed to fetch quote details:", e, file=sys.stderr)
        return 1
    for d in details:
        price = d["price"]
        ch = d["change"]
        pct = d["changePercent"]
        name = d["name"] or ""
        print(f"{d['symbol']}\t{name}\tPrice: {price}\tChange: {ch} ({pct}%)")
    return 0

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Get top trending stocks from Yahoo Finance")
    p.add_argument("-n", "--count", type=int, default=10, help="number of trending symbols to fetch")
    args = p.parse_args()
    sys.exit(main(count=args.count))