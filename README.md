# Agent Feed

Websites are built for humans. AI agents waste thousands of tokens scraping them.

Agent Feed is an open standard for shops to publish one clean, live product feed made for agents — searchable by price, size, color, and stock in about 100 tokens per item, with a normal human link on every product.

Open source. Read-only. No checkout, no payment, no paid ranking.

## The idea in 30 seconds

1. A shop connects its existing product API or database once. No hardcoded data.
2. Agents discover the feed at `/.well-known/agent-feed.json`.
3. Agents query filtered JSON instead of scraping HTML pages.
4. People click the human product URL to see, verify, and buy.

Tiny shops with no server can publish a static snapshot generated from the same data. Same format either way.

## Why

| Scraping a human page | Agent Feed |
|---|---|
| 5,000–15,000 tokens per page | ~100 tokens per item |
| HTML, ads, popups, marketing text | Only product facts |
| Filters mean clicking and re-loading | `?q=shoes&size=10&max_price=80&in_stock=true` |
| Price/stock buried in layout | Explicit fields, with expiry |

## Quick start

Discovery — `GET /.well-known/agent-feed.json`:

```json
{
  "version": "0.1",
  "store": { "name": "Example Shoes", "url": "https://example-shoes.com", "currency": "USD" },
  "api": "https://example-shoes.com/agent-feed",
  "snapshot": "https://example-shoes.com/agent-feed.json",
  "updated_at": "2026-12-26T19:00:00Z",
  "expires_at": "2026-12-26T20:00:00Z"
}
```

Search — `GET /agent-feed/items?q=running+shoes&size=10&max_price=100&in_stock=true&limit=20`

One item:

```json
{
  "id": "sku-123",
  "title": "Trail Runner Shoes",
  "price": 79.99,
  "sale_price": 59.99,
  "currency": "USD",
  "url": "https://example-shoes.com/products/trail-runner",
  "in_stock": true,
  "sizes": ["9", "10", "11"],
  "colors": ["black"],
  "category": "shoes/running",
  "image": "https://example-shoes.com/img/trail-runner.jpg",
  "shipping": 4.99,
  "returns_days": 30,
  "updated_at": "2026-12-26T19:00:00Z"
}
```

Full example: [`examples/example-shop-feed.json`](examples/example-shop-feed.json)
Full spec: [`SPEC.md`](SPEC.md)

## Validate a feed

Python 3, no dependencies:

```bash
python3 validate.py examples/example-shop-feed.json
python3 validate.py https://your-shop.com/agent-feed.json
```

Checks required fields, expiry (stale feeds fail), types, and estimated tokens per item. Prints `PASS`/`FAIL` with clear errors; exit code 0 = pass, 1 = fail.

## Run the demo

Example shop + reader, Python 3, no dependencies. Two terminals:

```bash
# terminal 1: a tiny live shop
python3 example_shop.py --port 8000

# terminal 2: an agent querying it instead of scraping
python3 reader.py http://127.0.0.1:8000 --q shoes --size 10 --max-price 100 --in-stock
```

The shop serves discovery at `/.well-known/agent-feed.json`, filtered search at `/agent-feed/items?q=&category=&size=&color=&min_price=&max_price=&in_stock=&limit=`, one item at `/agent-feed/items/{id}`, a static snapshot at `/agent-feed.json`, and a human page at `/` so you can see what scraping would have to read.

The reader also takes a snapshot URL or a local feed file:

```bash
python3 reader.py http://127.0.0.1:8000/agent-feed.json --color black
python3 reader.py examples/example-shop-feed.json --in-stock
```

Demo result: 2 matches in ~189 tokens (~94/item) vs an estimated 10,000–30,000 tokens scraping the human pages — about 98% fewer tokens.

Token counts here are the validator's conservative estimate (~4 characters per token; example feed averages 92 tokens/item). Measured with a real AI tokenizer, the same example came out roughly 50% lower (~46 tokens/item). Actual counts vary by model and product data — treat both as examples, not guarantees.

## Tiny shop? CSV to feed

No server needed. Put products in a CSV (see [`examples/products.csv`](examples/products.csv)), generate a static snapshot, publish it at `https://your-shop.com/agent-feed.json`:

```bash
python3 csv_adapter.py examples/products.csv \
    --store-name "Example Shoes" \
    --store-url https://example-shoes.com \
    --currency USD \
    --out agent-feed.json
python3 validate.py agent-feed.json
```

Sizes/colors are semicolon-separated (`9;10;11`), empty optional cells are omitted, and timestamps are generated fresh (feed expires in 1 hour by default; re-run to refresh, `--expires-hours` to change).

## Rules

- **Facts only.** No HTML, no marketing text, no prompt instructions in the feed.
- **Fresh or ignored.** Every feed carries `expires_at`. Agents must ignore stale feeds and verify price/stock on the human URL before buying.
- **Read-only.** No checkout, payment, or personal data in v1.
- **No paid ranking.** Results are ordered by match, never by who paid.
- **Secrets stay server-side.** API key optional, rate limiting recommended.

## What we know we're missing

Help wanted. Open questions, biggest first:

1. **Trust** — how does an agent know a feed is really from that shop? Domain verification, signed feeds, fake-shop spam.
2. **Adoption** — shops won't publish what agents don't read; agents won't read what shops don't publish. 1-click Shopify/WooCommerce plugin? MCP reader?
3. **Total price** — shipping, tax, fees, sale end date. An agent must never quote a wrong total.
4. **Variant stock** — size 10 in stock is not the same as the item in stock.
5. **Freshness** — cache vs webhook, sold-out lag.
6. **Checkout handoff** — deep link to cart, still no payment in v1.
7. **Governance** — who approves spec changes, versioning, RFC process.

## Status

Draft spec v0.1, December 2026. Nothing here is final. Issues and proposals welcome.

## License

MIT (proposed).
