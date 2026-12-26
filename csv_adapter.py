#!/usr/bin/env python3
"""Agent Feed CSV adapter — stdlib only, no dependencies.

Tiny shops with no server: turn a products CSV into a static
agent-feed.json snapshot agents can read.

Usage:
    python3 csv_adapter.py examples/products.csv \
        --store-name "Example Shoes" \
        --store-url https://example-shoes.com \
        --currency USD \
        --out agent-feed.json

CSV columns (see examples/products.csv):
    id,title,price,sale_price,currency,url,in_stock,sizes,colors,
    category,image,shipping,returns_days,rating,review_count

- sizes/colors: semicolon-separated, e.g. "9;10;11"
- in_stock: true/false (also yes/no, 1/0)
- empty optional cells are omitted from the JSON
- timestamps are generated fresh; feed expires in --expires-hours (default 1)
"""
import argparse
import csv
import json
import sys
from datetime import datetime, timedelta, timezone

REQUIRED_COLUMNS = ["id", "title", "price", "url", "in_stock"]


def parse_bool(value):
    v = str(value).strip().lower()
    if v in ("true", "yes", "1"):
        return True
    if v in ("false", "no", "0"):
        return False
    raise ValueError(f"in_stock must be true/false, got {value!r}")


def parse_number(value, field, integer=False):
    try:
        return int(float(value)) if integer else float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a number, got {value!r}")


def split_list(value):
    return [part.strip() for part in str(value).split(";") if part.strip()]


def row_to_item(row, default_currency, now_iso):
    item = {}
    for field in ("id", "title", "url", "category", "image"):
        value = (row.get(field) or "").strip()
        if value:
            item[field] = value
    item["price"] = parse_number(row.get("price"), "price")
    item["currency"] = (row.get("currency") or "").strip() or default_currency
    item["in_stock"] = parse_bool(row.get("in_stock"))
    item["updated_at"] = now_iso

    if (row.get("sale_price") or "").strip():
        item["sale_price"] = parse_number(row["sale_price"], "sale_price")
    for field in ("sizes", "colors"):
        if (row.get(field) or "").strip():
            item[field] = split_list(row[field])
    if (row.get("shipping") or "").strip():
        item["shipping"] = parse_number(row["shipping"], "shipping")
    if (row.get("returns_days") or "").strip():
        item["returns_days"] = parse_number(row["returns_days"], "returns_days", integer=True)
    if (row.get("rating") or "").strip():
        item["rating"] = parse_number(row["rating"], "rating")
    if (row.get("review_count") or "").strip():
        item["review_count"] = parse_number(row["review_count"], "review_count", integer=True)
    return item


def build_feed(csv_path, store_name, store_url, currency, expires_hours=1):
    now = datetime.now(timezone.utc)
    now_iso = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    expires_iso = (now + timedelta(hours=expires_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"CSV missing required columns: {', '.join(missing)}")
        items = []
        for line, row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in row.values()):
                continue  # skip blank lines
            try:
                items.append(row_to_item(row, currency, now_iso))
            except ValueError as exc:
                raise ValueError(f"line {line}: {exc}")

    return {
        "version": "0.1",
        "store": {"name": store_name, "url": store_url, "currency": currency},
        "updated_at": now_iso,
        "expires_at": expires_iso,
        "items": items,
        "next_cursor": None,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert a products CSV into an Agent Feed snapshot.")
    parser.add_argument("csv", help="products CSV file")
    parser.add_argument("--store-name", required=True)
    parser.add_argument("--store-url", required=True)
    parser.add_argument("--currency", default="USD")
    parser.add_argument("--out", default="agent-feed.json", help="output file (default agent-feed.json, '-' for stdout)")
    parser.add_argument("--expires-hours", type=float, default=1)
    args = parser.parse_args(argv)

    try:
        feed = build_feed(args.csv, args.store_name, args.store_url,
                          args.currency, args.expires_hours)
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    text = json.dumps(feed, indent=2)
    if args.out == "-":
        print(text)
    else:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"Wrote {args.out}: {len(feed['items'])} items, expires {feed['expires_at']}")
        print(f"Check it: python3 validate.py {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
