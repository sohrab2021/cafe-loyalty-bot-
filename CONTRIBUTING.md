# Contributing

Thanks for helping improve Cafe Loyalty Bot. This is a free, self-hosted tool
for small cafes everywhere; contributions that make it easier for a cafe in
any country to adopt — clearer docs, better translations, configuration
instead of hardcoded sample data, tests — are especially welcome.

Please read the [Code of Conduct](CODE_OF_CONDUCT.md). For anything larger
than a small fix, open an issue first so we can agree on the approach before
you spend time on code.

## Development setup

1. Use Python 3.10+ (CI uses Python 3.12).
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt pytest ruff`.
4. Run checks: `python -m compileall -q bot.py cart_core.py i18n.py tests`, `pytest -q`, and `ruff check bot.py cart_core.py i18n.py tests --select E9,F63,F7,F82`.

You do not need a real cafe or a production bot token to work on the code:
the test suite covers the cart core and translations without Telegram.
Never test broadcasts, point changes or redemptions against a live cafe's
database or customers.

## Pull requests

- Keep changes focused and explain the user-visible impact.
- Add or update tests for behavior changes.
- Preserve existing SQLite tables and customer data; use additive migrations,
  and keep existing `.env` files working when you add configuration.
- Never commit secrets, real customer data, database files or backups.
- Keep all ten locale JSON files in sync. Add the same keys to every locale.
- Document new environment variables in `.env.example` and the README
  (and the translated READMEs when you can).
- Do not claim a deployment target works unless it has been tested with the
  bot's polling/webhook model.

## Translation

Persian and English are the reference locales. Keep keys identical across
`locales/*.json`; preserve placeholders such as `{name}`, `{points}` and
`{reward}`. Native-speaker corrections to any of the ten languages are a
great first contribution, as are translations of the README guides.

## Most wanted

- Move the cafe name, menu, prices/currency, rewards, contact phone and
  invite link out of the code into configuration (see
  [docs/CUSTOMIZATION.md](docs/CUSTOMIZATION.md) for where they live today).
- Localize the remaining Persian admin/CRM screens and product labels.
- Tests around points, redemptions and admin authorization.
