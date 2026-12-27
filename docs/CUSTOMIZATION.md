# Customizing the bot for your cafe

No code editing is needed. Cafe identity, menu, prices, rewards, currency,
contact phone, invite link and QR image are all configuration. Defaults are
neutral sample data ("My Cafe", a small sample menu in USD), so a fresh
install never shows another cafe's details.

## Two ways to configure

1. **Environment variables** in `.env` (see `.env.example`):
   `CAFE_NAME`, `CAFE_CONTACT_PHONE`, `CAFE_INVITE_LINK`, `CAFE_QR_PATH`,
   `CAFE_CURRENCY`, `CAFE_PRICE_MULTIPLIER`, `CAFE_ORDER_PREFIX`, plus JSON
   overrides `CAFE_MENU_JSON` and `CAFE_REWARDS_JSON`.
2. **A JSON file** for menu and rewards: copy `cafe.config.example.json` to
   `cafe.config.json` and edit it (or point `CAFE_CONFIG_PATH` at your file).
   `cafe.config.json` is git-ignored. Environment variables win over the file.

## Menu format

Categories are `food`, `pizza`, `hot` and `cold` (the menu buttons).
Each item is `["Name", price]`, except `pizza`, whose items are
`["Name", single_price, double_price]`. Prices are numbers in *price units*;
the stored amount is `price * CAFE_PRICE_MULTIPLIER`. Keep the multiplier at
`1` for normal prices, or set `1000` if your menu is written in thousands
(for example prices in thousand Toman with `CAFE_CURRENCY=تومان`).

Rewards are `{"1": {"name": "Free cookie", "points": 100}, ...}`.

Invalid configuration (empty menu, non-positive prices or points, missing
config file) stops the bot at startup with a clear error instead of failing
later in front of customers. `ADMIN_ID` must be a positive numeric Telegram
ID; the bot refuses to start without a valid one.

## Checklist before inviting customers

1. Set `BOT_TOKEN` and your numeric `ADMIN_ID` in `.env`.
2. Set `CAFE_NAME`, and optionally `CAFE_CONTACT_PHONE`, `CAFE_INVITE_LINK`
   (`https://t.me/<your_bot_username>`) and `CAFE_QR_PATH` (your own QR
   image; empty means no QR photo is sent).
3. Put your real menu, prices, currency and rewards in `cafe.config.json`.
4. Set `DEFAULT_LANG` to one of `fa, en, ar, ru, zh, es, fr, de, tr, hi`.
   Customers can switch with `/language`. Product names come from your menu
   config; admin/CRM screens are currently Persian.
5. Run `pytest -q`, then walk through `/start`, the menu, cart checkout,
   `/rewards`, and one admin flow (`/addpoints`) with a test account.
6. Keep your real `.env`, `cafe.config.json`, database and backups out of
   Git; `.gitignore` already covers them.

Existing deployments keep working: the database schema is unchanged, and an
operator who wants the previous sample menu can reproduce it in
`cafe.config.json` with `CAFE_PRICE_MULTIPLIER=1000`.
