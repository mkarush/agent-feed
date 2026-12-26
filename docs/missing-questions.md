# Missing questions

These are the open problems we know about. Help is welcome on all of them.
Open an issue with your idea.

## 1. Trust

How does an agent know a feed really comes from that shop?
A fake shop could publish fake prices, or copy a real shop's feed.

Ideas to explore: feed must live on the shop's own domain, signed feeds,
domain verification. What is simple enough for a small shop?

## 2. Adoption

Shops will not publish a feed that agents do not read.
Agents will not read feeds that shops do not publish.
This is the chicken-and-egg problem.

Ideas to explore: one-click Shopify/WooCommerce plugin, an MCP reader
agents can install today, starting with small shops instead of big platforms.

## 3. Total price

The item price is not the full price. Shipping, tax, and fees change the total.
An agent must never quote a wrong total to a person.

What fields do we need? Shipping per item or per order? Tax included or not?
Sale end date? Currency conversion?

## 4. Variant stock

"Item in stock" is not enough. Size 10 may be sold out while size 9 is available.
Stock should be per variant: size + color.

How do we show this and still keep about 100 tokens per item?

## 5. Freshness

Prices and stock change. A cached feed can be wrong.
Today every feed has `expires_at`, and agents must check the human link
before buying. Is that enough?

Ideas to explore: shorter expiry, webhooks when stock changes,
"sold out" updates pushed by the shop.

## 6. Checkout handoff

V1 is read-only: the agent finds the product, the person buys on the human site.
Later, can the feed deep-link to a cart with the item already added?

No payment and no personal data in the feed. Where is the safe line?

## 7. Governance

Who approves changes to the spec? How are versions numbered?
What happens when two shops want opposite things?

For now: open issues, discuss in public, MIT license.
A simple RFC process may come later.

## Also open

- Category names: one shared list, or free text per shop?
- Search quality: synonyms, ranking rules, still no paid ranking.
- Language and accessibility fields.
- Returns, warranty, and condition (new/used) fields.
- Abuse: competitors scraping feeds to undercut prices, rate limits.
- Privacy: no user data in feeds, no different prices for different agents.
