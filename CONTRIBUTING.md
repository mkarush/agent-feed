# Contributing to Agent Feed

Welcome. Agent Feed is an open draft, not a finished standard.
Small ideas, questions, and fixes are all useful.

## Ways to help

- **Ask a question** — open an issue. If something is unclear, that is a bug in the spec.
- **Propose a spec change** — open an issue first. Say the problem, your idea, and an example.
- **Fix code or docs** — open a pull request.
- **Try it** — run the validator on a feed and tell us what broke.

## Proposing a spec change

1. Open an issue. Title: `[spec] short summary`
2. Write three things:
   - Problem: what is missing or wrong?
   - Idea: what should change?
   - Example: show the JSON before and after.
3. We discuss in the issue. If we agree, send a pull request that updates `SPEC.md` and the example feed.

Big changes need discussion first. Small typo and wording fixes can go straight to a pull request.

## Branch names

- `feature/<name>` — new thing, for example `feature/csv-adapter`
- `fix/<name>` — bug or doc fix, for example `fix/readme-typo`
- `spec/<name>` — spec change, for example `spec/variant-stock`

Work on a branch, then open a pull request into `main`.
Do not push directly to `main`.

## Rules that do not change

- **Facts only in feeds.** No HTML, no marketing text.
- **No prompt instructions in feeds.** A feed must never tell an agent what to do, say, or recommend.
- **No paid ranking.** Results are ordered by match, never by who paid.
- **Fresh or ignored.** Every feed has `expires_at`. Agents ignore stale feeds and check price and stock on the human link before buying.
- **Read-only in v1.** No checkout, no payment, no personal data.

If a change breaks one of these rules, it will not be merged.
If you think a rule itself is wrong, open an issue and make the case.

## Code style

- Python 3, standard library only. No dependencies to install.
- Keep it simple. A shop owner should be able to read the code.
- Test your change: run `python validate.py examples/example-shop-feed.json`
  and the demo in the README.

## License

By contributing, you agree your work is released under the MIT license.
