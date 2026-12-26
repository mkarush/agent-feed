#!/usr/bin/env python3
"""Agent Feed validator — stdlib only, no dependencies.

Usage:
    python3 validate.py <feed.json | https://shop.com/agent-feed.json>

Checks a feed against SPEC.md v0.1: required fields, expiry, types,
and estimated tokens per item. Prints PASS/FAIL. Exit 0 = pass, 1 = fail.
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone

ITEM_REQUIRED = ["id", "title", "price", "currency", "url", "in_stock", "updated_at"]
ITEM_OPTIONAL = ["sale_price", "sizes", "colors", "category", "image",
                 "shipping", "returns_days", "rating", "review_count"]


def parse_time(value):
    """Parse ISO-8601 UTC timestamp, return aware datetime or None."""
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def estimate_tokens(obj):
    """Rough token estimate: ~4 chars per token on compact JSON."""
    return max(1, round(len(json.dumps(obj, separators=(",", ":"))) / 4))


def load(source):
    if source.startswith(("http://", "https://")):
        req = urllib.request.Request(source, headers={"User-Agent": "agent-feed-validator/0.1"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read().decode("utf-8")
    with open(source, encoding="utf-8") as f:
        return f.read()


def validate(feed):
    errors, warnings = [], []
    now = datetime.now(timezone.utc)

    if not isinstance(feed, dict):
        return ["feed is not a JSON object"], warnings, []

    if not feed.get("version"):
        errors.append("missing required field: version")
    elif feed["version"] != "0.1":
        warnings.append(f"version is {feed['version']!r}, spec is '0.1'")

    store = feed.get("store")
    if not isinstance(store, dict):
        errors.append("missing required field: store (object)")
    else:
        for field in ("name", "url", "currency"):
            if not store.get(field):
                errors.append(f"missing required field: store.{field}")
        if store.get("url") and not str(store["url"]).startswith(("http://", "https://")):
            errors.append("store.url must start with http:// or https://")

    updated = parse_time(feed.get("updated_at"))
    if feed.get("updated_at") is None:
        errors.append("missing required field: updated_at")
    elif updated is None:
        errors.append(f"updated_at is not a valid ISO-8601 timestamp: {feed['updated_at']!r}")

    expires = parse_time(feed.get("expires_at"))
    if feed.get("expires_at") is None:
        errors.append("missing required field: expires_at (stale feeds must be ignorable)")
    elif expires is None:
        errors.append(f"expires_at is not a valid ISO-8601 timestamp: {feed['expires_at']!r}")
    elif expires <= now:
        errors.append(f"feed is STALE: expires_at {feed['expires_at']} is in the past — agents must ignore it")
    if updated and expires and expires <= updated:
        errors.append("expires_at must be after updated_at")

    items = feed.get("items")
    token_counts = []
    if not isinstance(items, list):
        errors.append("missing required field: items (array)")
        items = []
    elif not items:
        warnings.append("items is empty")

    seen_ids = set()
    for i, item in enumerate(items):
        label = f"items[{i}]" + (f" ({item.get('id')})" if isinstance(item, dict) and item.get("id") else "")
        if not isinstance(item, dict):
            errors.append(f"{label}: not an object")
            continue
        for field in ITEM_REQUIRED:
            if field not in item or item[field] in (None, ""):
                errors.append(f"{label}: missing required field: {field}")
        if item.get("id") in seen_ids:
            errors.append(f"{label}: duplicate id {item['id']!r}")
        seen_ids.add(item.get("id"))
        if "price" in item and (not isinstance(item["price"], (int, float)) or isinstance(item["price"], bool) or item["price"] < 0):
            errors.append(f"{label}: price must be a non-negative number")
        if "in_stock" in item and not isinstance(item["in_stock"], bool):
            errors.append(f"{label}: in_stock must be true or false")
        if item.get("url") and not str(item["url"]).startswith(("http://", "https://")):
            errors.append(f"{label}: url must start with http:// or https:// (human link)")
        if item.get("updated_at") and parse_time(item["updated_at"]) is None:
            errors.append(f"{label}: updated_at is not a valid ISO-8601 timestamp")
        if isinstance(item.get("sale_price"), (int, float)) and isinstance(item.get("price"), (int, float)) \
                and item["sale_price"] >= item["price"]:
            warnings.append(f"{label}: sale_price is not below price")
        missing_optional = [f for f in ITEM_OPTIONAL if f not in item]
        if missing_optional:
            warnings.append(f"{label}: missing optional fields: {', '.join(missing_optional)}")
        tokens = estimate_tokens(item)
        token_counts.append(tokens)
        if tokens > 150:
            warnings.append(f"{label}: ~{tokens} tokens, over the ~100 token/item target")

    return errors, warnings, token_counts


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    source = argv[1]
    try:
        feed = json.loads(load(source))
    except Exception as exc:  # file, network, or JSON error
        print(f"FAIL: could not load feed from {source}: {exc}")
        return 1

    errors, warnings, token_counts = validate(feed)

    for warning in warnings:
        print(f"WARN: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if token_counts:
        print(f"Items: {len(token_counts)} | tokens/item: min {min(token_counts)}, "
              f"avg {round(sum(token_counts) / len(token_counts))}, max {max(token_counts)} "
              f"(target ~100, scraping a page is 5,000-15,000)")

    if errors:
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"PASS: feed is valid ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
