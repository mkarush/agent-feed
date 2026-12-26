# Roadmap

Agent Feed is built in small steps. Each step must work on its own.

## V1 — this week (Dec 26, 2026 – Jan 1, 2027)

Goal: prove the idea with working code, then share it in public.

- [x] Draft spec v0.1 — `SPEC.md`
- [x] README and example shop feed
- [x] **Validator** — `validate.py` checks fields, expiry, and tokens per item. Example feed: about 92 tokens per item.
- [x] **Example shop + reader** — `example_shop.py` serves a live feed with filters; `reader.py` searches it. Demo: 2 matches in 189 tokens, vs 10,000–30,000 tokens scraping.
- [ ] **CSV adapter** — small shop uploads a CSV of products, gets an `agent-feed.json`. No server needed.
- [ ] Polish README, add screenshots of the demo.
- [ ] **Friday Jan 1, 2027: share on LinkedIn** with the GitHub link. Ask: what are we missing?

## Next — after feedback

Order may change based on what people say.

- [ ] JSON Schema for the feed, so any language can validate.
- [ ] Token benchmark: same search by scraping vs Agent Feed, published numbers.
- [ ] Human viewer: paste a feed URL, see it as a simple product page.
- [ ] WooCommerce and Shopify plugins: one click to publish a feed.
- [ ] MCP reader: agents search feeds as a tool call, `search_items(store, filters)`.

## Later — hard problems

See [missing-questions.md](missing-questions.md).

- [ ] **Trust** — prove a feed really comes from that shop. Signed feeds, domain verification.
- [ ] **Variant stock** — stock per size and color, not only per item.
- [ ] **Total price** — shipping, tax, and fees, so agents never quote a wrong total.
- [ ] **Freshness** — webhooks or faster updates when stock changes.
- [ ] **Checkout handoff** — deep link to the shop cart. Still no payment in the feed.
- [ ] **Governance** — who approves spec changes, versioning rules.

## Not planned

- Checkout or payment inside the feed.
- Paid ranking or ads in results.
- A central database of all shops. Each shop publishes its own feed on its own domain.
