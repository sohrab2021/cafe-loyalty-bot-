# Coding agent instructions — Cafe Loyalty Bot

This is a self-hosted Telegram loyalty bot. Preserve its existing deployment model, SQLite customer data, and ten-language interface unless a separately approved design change says otherwise.

## Before editing

1. Read README, CONTRIBUTING, relevant bot modules, database code, locale files, tests, Docker files, and open PRs.
2. Record the current behavior and define a small acceptance test for the requested change.
3. Use one task-specific branch. Keep each commit focused; avoid unrelated formatting, dependency churn, or a full rewrite.
4. Do not run destructive database, reset, cleanup, broadcast, or production Telegram actions.

## Reliability and data safety

- Preserve existing SQLite tables and customer records. Schema changes must be additive, backed by an explicit migration/backup plan, and tested against a copy of an existing database.
- Never commit `.env`, bot tokens, real customer records, database files, backups, logs containing personal data, or production identifiers.
- Keep Telegram handlers safe under duplicate updates and retries. Avoid duplicate point awards, redemptions, orders, or broadcasts; use transaction boundaries and idempotency where appropriate.
- Bound external calls with timeouts. Retry only transient failures, with a small bounded retry count and backoff; do not retry non-idempotent operations blindly.
- Validate administrator authorization on the server-side handler, not only in the UI.
- Preserve the self-hosted model. Do not add a hosted dependency or expose new ports without an explicit need and documentation.

## Localization

- Keep all ten locale JSON files structurally in sync.
- Add the same keys to every locale and preserve placeholders exactly (for example `{name}`, `{points}`, `{reward}`).
- Validate JSON and key parity after locale changes. Persian and English remain the reference locales.
- Update README language variants and `.env.example` when configuration or user-facing behavior changes.

## Checks and delivery

Run the repository's established checks when relevant:

```bash
python -m compileall -q bot.py cart_core.py i18n.py tests
pytest -q
ruff check bot.py cart_core.py i18n.py tests --select E9,F63,F7,F82
bash -n install.sh install-termux.sh scripts/backup.sh scripts/import-existing-db.sh
docker compose config --quiet
docker build -t cafe-loyalty-bot:test .
```

- Add regression tests for changed behavior, especially duplicate Telegram updates, points/rewards, permissions, and persistence.
- Review the full diff and verify no secrets or customer data were introduced.
- Keep PRs small and include exact test results, migration impact, and deployment notes. Use Draft while CI or external prerequisites are pending.
- Do not claim production readiness based on unit tests alone; test the actual polling/webhook and Docker deployment path before making that claim.

## Inspiration and attribution

The upstream collection https://github.com/flowith-ai/awesome-gpt-6.3-astra is a source of ideas and examples, not a dependency. Adapt relevant patterns only after checking their license, provenance, security, resource cost, and fit for this bot. Credit original work; do not copy media or unlicensed code.
