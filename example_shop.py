#!/usr/bin/env python3
"""Agent Feed example shop — stdlib only, no dependencies.

A tiny live shop an agent can query instead of scraping HTML.

Usage:
    python3 example_shop.py [--port 8000]

Endpoints:
    GET /.well-known/agent-feed.json   discovery
    GET /agent-feed.json               static snapshot (same items)
    GET /agent-feed/items?q=&category=&size=&color=&min_price=&max_price=&in_stock=true&limit=20
    GET /agent-feed/items/{id}         one item
    GET /                              human page (what scraping would read)

Data comes from examples/example-shop-feed.json. Timestamps are
generated fresh at request time so the feed is never stale.
"""
import argparse
import json
import os
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
FEED_PATH = os.path.join(HERE, "examples", "example-shop-feed.json")


def load_items():
    with open(FEED_PATH, encoding="utf-8") as f:
        feed = json.load(f)
    return feed.get("store", {}), feed.get("items", [])


STORE, ITEMS = load_items()


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fresh_item(item):
    """Copy an item with a fresh updated_at."""
    out = dict(item)
    out["updated_at"] = now_iso()
    return out


def effective_price(item):
    return item.get("sale_price", item.get("price", 0))


def matches(item, params):
    def one(name):
        values = params.get(name)
        return values[0] if values else None

    q = one("q")
    if q:
        haystack = (item.get("title", "") + " " + item.get("category", "")).lower()
        if not all(word in haystack for word in q.lower().split()):
            return False
    category = one("category")
    if category and not item.get("category", "").lower().startswith(category.lower()):
        return False
    size = one("size")
    if size and size not in [str(s) for s in item.get("sizes", [])]:
        return False
    color = one("color")
    if color and color.lower() not in [str(c).lower() for c in item.get("colors", [])]:
        return False
    min_price = one("min_price")
    if min_price is not None:
        try:
            if effective_price(item) < float(min_price):
                return False
        except ValueError:
            return False
    max_price = one("max_price")
    if max_price is not None:
        try:
            if effective_price(item) > float(max_price):
                return False
        except ValueError:
            return False
    in_stock = one("in_stock")
    if in_stock is not None:
        want = in_stock.lower() in ("true", "1", "yes")
        if bool(item.get("in_stock")) != want:
            return False
    return True


def discovery(host):
    base = f"http://{host}"
    return {
        "version": "0.1",
        "store": STORE,
        "api": f"{base}/agent-feed",
        "snapshot": f"{base}/agent-feed.json",
        "updated_at": now_iso(),
        "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def snapshot():
    return {
        "version": "0.1",
        "store": STORE,
        "updated_at": now_iso(),
        "expires_at": (datetime.now(timezone.utc) + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "items": [fresh_item(i) for i in ITEMS],
        "next_cursor": None,
    }


HUMAN_PAGE = """<!DOCTYPE html>
<html><head><title>Example Shoes — Best Shoes Online!!! SALE SALE SALE</title></head>
<body>
<nav>Home | Men | Women | Kids | Sale | Clearance | Brands | Stores | Help | Cart (0)</nav>
<div class="banner">FREE SHIPPING OVER $50!!! Use code SHOES20. Sign up for our newsletter!
Accept cookies? We value your privacy. Download our app!</div>
<h1>Example Shoes</h1>
{products}
<footer>About us | Careers | Privacy | Terms | Returns | Shipping | FAQ | Sitemap
Copyright Example Shoes. Follow us on social media. Join rewards.</footer>
</body></html>"""


def human_page():
    cards = []
    for i in ITEMS:
        price = effective_price(i)
        cards.append(
            f'<div class="product"><h2>{i["title"]}</h2>'
            f'<p class="price">${price:.2f}</p>'
            f'<p>Sizes: {", ".join(i.get("sizes", []))} | Colors: {", ".join(i.get("colors", []))}</p>'
            f'<p>{"In stock" if i.get("in_stock") else "Out of stock"}</p>'
            f'<a href="{i["url"]}">View product</a></div>'
        )
    return HUMAN_PAGE.format(products="\n".join(cards))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"{self.command} {self.path}")

    def send_json(self, obj, status=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        params = parse_qs(parsed.query)
        host = self.headers.get("Host", "localhost")

        if path == "/.well-known/agent-feed.json":
            self.send_json(discovery(host))
        elif path == "/agent-feed.json":
            self.send_json(snapshot())
        elif path == "/agent-feed/items":
            try:
                limit = int(params.get("limit", ["20"])[0])
            except ValueError:
                limit = 20
            limit = max(1, min(limit, 50))
            found = [fresh_item(i) for i in ITEMS if matches(i, params)]
            self.send_json({
                "items": found[:limit],
                "next_cursor": None,
                "updated_at": now_iso(),
            })
        elif path.startswith("/agent-feed/items/"):
            item_id = unquote(path[len("/agent-feed/items/"):])
            for item in ITEMS:
                if str(item.get("id")) == item_id:
                    self.send_json(fresh_item(item))
                    return
            self.send_json({"error": "item not found", "id": item_id}, status=404)
        elif path == "/":
            body = human_page().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_json({"error": "not found", "path": path}, status=404)


def main():
    parser = argparse.ArgumentParser(description="Agent Feed example shop")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Example shop: http://{args.host}:{args.port}/")
    print(f"Discovery:    http://{args.host}:{args.port}/.well-known/agent-feed.json")
    print(f"Search:       http://{args.host}:{args.port}/agent-feed/items?q=shoes&in_stock=true")
    print("Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
