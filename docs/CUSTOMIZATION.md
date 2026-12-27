# Customizing the bot for your cafe

This project began as one cafe's own bot, and that cafe's sample data is still
hardcoded in a few places. There is currently **no environment variable** for
the cafe name, menu, prices, rewards, phone number or invite link. Work
through this checklist before inviting your own customers; otherwise they
will see the sample cafe's name, menu and contact details.

## Checklist

1. **Cafe name** — `CAFE_NAME` near the end of `bot.py`, and the `welcome`
   and `invite_text` strings in every `locales/*.json` file you plan to use.
2. **Menu and prices** — `CAFE_MENU` exists in **two** places that must be
   kept identical: `cart_core.py` (used for cart pricing) and `bot.py`
   (used for the menu display). Prices are integers in *thousand Toman*;
   `cart_core.format_toman` renders amounts with the word "تومان". If your
   cafe uses another currency, adjust both the prices and `format_toman`.
   Note the special `pizza` category, whose items carry two prices
   (single/double); other categories carry one price per item.
3. **Rewards** — the `REWARDS` dictionary near the top of `bot.py`
   (reward name and points cost).
4. **Contact phone number** — hardcoded in the checkout confirmation and
   order-call messages in `bot.py`. Replace it with your cafe's number, or
   remove the line.
5. **Invite link and QR code** — the invite handler in `bot.py` links to
   the original cafe's bot and sends `king_cafe_qr.png`. Point the link at
   your own bot's `https://t.me/<your_bot_username>` address and replace
   or remove the QR image.
6. **Language** — set `DEFAULT_LANG` in `.env` to one of
   `fa, en, ar, ru, zh, es, fr, de, tr, hi`. Customers can switch language
   themselves with `/language`. Product names and admin/CRM screens are
   currently Persian regardless of this setting.
7. **Administrator** — set `ADMIN_ID` in `.env` to your own numeric
   Telegram ID. Admin commands check this ID on every handler.

## After customizing

- Run the test suite (`pytest -q`) — the locale tests check that all ten
  `locales/*.json` files keep the same keys.
- Start the bot with a test account and walk through `/start`, the menu,
  cart checkout, `/rewards`, and one admin flow (`/addpoints`) before
  sharing the bot link publicly.
- Keep your real `.env`, database and backups out of Git; `.gitignore`
  already covers them.

## Help remove this checklist

Moving cafe identity, menu and currency into configuration (environment
variables or a small config file) is the project's most wanted improvement.
If you implement it, please keep existing deployments working: current
operators' databases and `.env` files must keep functioning. See
[CONTRIBUTING.md](../CONTRIBUTING.md).
