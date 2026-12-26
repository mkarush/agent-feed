#!/usr/bin/env python3
"""Agent Feed reader — stdlib only, no dependencies.

What an agent does instead of scraping: discover the feed, query with
filters, print matches with human links, and count the tokens used
versus scraping human pages.

Usage:
    python3 reader.py http://127.0.0.1:8000 --q shoes --size 10 --max-price 100 --in-stock
    python3 reader.py https://shop.com/agent-feed.json --q shoes
    python3 reader.py examples/example-shop-feed.json --in-stock

The first argument can be:
    - a shop base URL (reader fetches /.well-known/agent-feed.json, then the live API)
    - a feed/snapshot URL ending in .json
    - a local feed JSON file (filters applied locally)

Token estimate: ~4 chars per token on compact JSON, same as validate.py.
Scraping estimate: 5,000-15,000 tokens per human product page (SPEC.md).
"""
import argparse
import json
import sys
import urllib.parse
import urllib.request

SCRAPE_LOW = 5000
SCRAPE_HIGH = 15000


def estimate_tokens(obj):
    return max(1, round(len(json.dumps(obj, separators=(",", ":"))) / 4))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "agent-feed-reader/0.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def effective_price(item):
    return item.get("sale_price", item.get("price", 0))


def matches(item, args):
    if args.q:
        haystack = (item.get("title", "") + " " + item.get("category", "")).lower()
        if not all(w in haystack for w in args.q.lower().split()):
            return False
    if args.category and not item.get("category", "").lower().startswith(args.category.lower()):
        return False
    if args.size and args.size not in [str(s) for s in item.get("sizes", [])]:
        return False
    if args.color and args.color.lower() not in [str(c).lower() for c in item.get("colors", [])]:
        return False
    if args.min_price is not None and effective_price(item) < args.min_price:
        return False
    if args.max_price is not None and effective_price(item) > args.max_price:
        return False
    if args.in_stock and not item.get("in_stock"):
        return False
    return True


def query_params(args):
    params = {}
    if args.q:
        params["q"] = args.q
    if args.category:
        params["category"] = args.category
    if args.size:
        params["size"] = args.size
    if args.color:
        params["color"] = args.color
    if args.min_price is not None:
        params["min_price"] = args.min_price
    if args.max_price is not None:
        params["max_price"] = args.max_price
    if args.in_stock:
        params["in_stock"] = "true"
    params["limit"] = args.limit
    return params


def load_items(source, args):
    """Return (store_name, items, how) for a base URL, feed URL, or file."""
    if source.startswith(("http://", "https://")):
        if source.endswith(".json"):
            feed = fetch_json(source)
            items = [i for i in feed.get("items", []) if matches(i, args)][:args.limit]
            return feed.get("store", {}).get("name", source), items, "snapshot URL, filtered locally"
        base = source.rstrip("/")
        discovery = fetch_json(base + "/.well-known/agent-feed.json")
        api = discovery.get("api", base + "/agent-feed").rstrip("/")
        url = api + "/items?" + urllib.parse.urlencode(query_params(args))
        result = fetch_json(url)
        return (discovery.get("store", {}).get("name", base),
                result.get("items", []),
                f"live API {url}")
    with open(source, encoding="utf-8") as f:
        feed = json.load(f)
    items = [i for i in feed.get("items", []) if matches(i, args)][:args.limit]
    return feed.get("store", {}).get("name", source), items, "local file, filtered locally"


def main():
    parser = argparse.ArgumentParser(description="Query an Agent Feed instead of scraping")
    parser.add_argument("source", help="shop base URL, feed .json URL, or local feed file")
    parser.add_argument("--q", help="search words, e.g. 'running shoes'")
    parser.add_argument("--category")
    parser.add_argument("--size")
    parser.add_argument("--color")
    parser.add_argument("--min-price", type=float)
    parser.add_argument("--max-price", type=float)
    parser.add_argument("--in-stock", action="store_true")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    args.limit = max(1, min(args.limit, 50))

    try:
        store, items, how = load_items(args.source, args)
    except Exception as exc:  # network, file, JSON errors all read the same to a user
        print(f"Could not read feed from {args.source}: {exc}", file=sys.stderr)
        return 1

    print(f"Store: {store}  (via {how})")
    if not items:
        print("No matches.")
        return 0

    for item in items:
        price = effective_price(item)
        sale = ""
        if item.get("sale_price") is not None and item["sale_price"] != item.get("price"):
            sale = f" (was ${item['price']:.2f})"
        stock = "in stock" if item.get("in_stock") else "out of stock"
        sizes = ", ".join(str(s) for s in item.get("sizes", []))
        print(f"- {item.get('title')} — ${price:.2f}{sale} {item.get('currency', '')}, {stock}"
              + (f", sizes {sizes}" if sizes else ""))
        print(f"  {item.get('url')}")

    feed_tokens = sum(estimate_tokens(i) for i in items)
    scrape_low = SCRAPE_LOW * len(items)
    scrape_high = SCRAPE_HIGH * len(items)
    saved = 100 * (1 - feed_tokens / scrape_low)
    print()
    print(f"Matches: {len(items)}")
    print(f"Agent Feed tokens: ~{feed_tokens} total (~{feed_tokens // len(items)}/item)")
    print(f"Scraping estimate: ~{scrape_low:,}-{scrape_high:,} tokens "
          f"({SCRAPE_LOW:,}-{SCRAPE_HIGH:,} per human page)")
    print(f"Saving: ~{saved:.1f}% fewer tokens than even the low scraping estimate")
    print("Verify price/stock on the human link before buying.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
