## What does this change?

<!-- One or two sentences: the problem and the fix. Link the issue if there is one. -->

## User-visible impact

<!-- What will cafe owners or customers notice? Note any .env, database or
     deployment changes an existing operator must make when upgrading. -->

## Checks

- [ ] `python -m compileall -q bot.py cart_core.py i18n.py tests`
- [ ] `pytest -q`
- [ ] `ruff check bot.py cart_core.py i18n.py tests --select E9,F63,F7,F82`
- [ ] Locale files stay in sync: same keys and placeholders in all ten `locales/*.json`
- [ ] New environment variables are documented in `.env.example` and the README
- [ ] No secrets, real customer data, database files or backups are included
- [ ] Existing SQLite tables and customer records are preserved (additive migrations only)
