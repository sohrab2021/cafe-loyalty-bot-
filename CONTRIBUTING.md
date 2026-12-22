# Contributing

Thanks for helping improve Cafe Loyalty Bot.

## Development setup

1. Use Python 3.10+ (CI uses Python 3.12).
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt pytest ruff`.
4. Run checks: `python -m compileall -q bot.py cart_core.py i18n.py tests`, `pytest -q`, and `ruff check bot.py cart_core.py i18n.py tests --select E9,F63,F7,F82`.

## Pull requests

- Keep changes focused and explain the user-visible impact.
- Add or update tests for behavior changes.
- Preserve existing SQLite tables and customer data; use additive migrations.
- Never commit secrets, real customer data, database files or backups.
- Keep all ten locale JSON files in sync. Add the same keys to every locale.
- Document new environment variables in `.env.example` and all relevant README translations.
- Do not claim a deployment target works unless it has been tested with the bot's polling/webhook model.

## Translation

Persian and English are the reference locales. Keep keys identical across `locales/*.json`; preserve placeholders such as `{name}`, `{points}` and `{reward}`.
