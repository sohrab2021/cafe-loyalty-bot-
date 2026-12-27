"""Cafe identity, menu and rewards configuration.

Configure your cafe without editing code, in either of two ways:

1. Environment variables (see .env.example): CAFE_NAME, CAFE_CONTACT_PHONE,
   CAFE_INVITE_LINK, CAFE_QR_PATH, CAFE_CURRENCY, CAFE_PRICE_MULTIPLIER,
   CAFE_ORDER_PREFIX, and JSON overrides CAFE_MENU_JSON / CAFE_REWARDS_JSON.
2. A JSON file: copy cafe.config.example.json to cafe.config.json (or point
   CAFE_CONFIG_PATH at your file) and edit it. Environment variables win
   over the file.

Defaults are neutral sample data, not any real cafe's details.
Menu prices are numbers in "price units"; the stored amount is
price * price_multiplier (default 1). Set price_multiplier to 1000 if your
menu prices are written in thousands, as the original sample menu was.
"""

import json
import os
from pathlib import Path

DEFAULT_MENU = {
    "food": {"title": "🍔 Food", "items": [["Sandwich", 8], ["Burger", 10], ["Fries", 5]]},
    "pizza": {"title": "🍕 Pizza", "items": [["Margherita", 9, 14], ["Pepperoni", 11, 17]]},
    "hot": {"title": "☕ Hot drinks", "items": [["Espresso", 3], ["Latte", 4], ["Tea", 2]]},
    "cold": {"title": "🥤 Cold drinks", "items": [["Lemonade", 4], ["Iced tea", 3]]},
}
DEFAULT_REWARDS = {
    "1": {"name": "Free cookie", "points": 100},
    "2": {"name": "Free small fries", "points": 500},
    "3": {"name": "Free drink of your choice", "points": 800},
}
DEFAULTS = {
    "cafe_name": "My Cafe",
    "contact_phone": "",
    "invite_link": "",
    "qr_path": "",
    "currency": "USD",
    "price_multiplier": 1,
    "order_prefix": "ORD",
    "menu": DEFAULT_MENU,
    "rewards": DEFAULT_REWARDS,
}
_ENV_KEYS = {
    "CAFE_NAME": "cafe_name", "CAFE_CONTACT_PHONE": "contact_phone",
    "CAFE_INVITE_LINK": "invite_link", "CAFE_QR_PATH": "qr_path",
    "CAFE_CURRENCY": "currency", "CAFE_ORDER_PREFIX": "order_prefix",
}


def _validate_menu(menu):
    if not isinstance(menu, dict) or not menu:
        raise ValueError("menu must be a non-empty object of categories")
    clean = {}
    for category, section in menu.items():
        items = section.get("items") if isinstance(section, dict) else None
        if not items:
            raise ValueError(f"menu category {category!r} needs a non-empty items list")
        clean_items = []
        for item in items:
            if not isinstance(item, (list, tuple)) or len(item) not in (2, 3):
                raise ValueError(f"menu item must be [name, price] or [name, single, double]: {item!r}")
            name, prices = str(item[0]).strip(), item[1:]
            if not name or any(not isinstance(p, (int, float)) or p <= 0 for p in prices):
                raise ValueError(f"menu item needs a name and positive prices: {item!r}")
            clean_items.append(tuple([name] + list(prices)))
        clean[str(category)] = {"title": str(section.get("title", category)), "items": clean_items}
    return clean


def _validate_rewards(rewards):
    if not isinstance(rewards, dict) or not rewards:
        raise ValueError("rewards must be a non-empty object")
    clean = {}
    for rid, reward in rewards.items():
        name = str(reward.get("name", "")).strip()
        points = reward.get("points")
        if not name or not isinstance(points, int) or points <= 0:
            raise ValueError(f"reward {rid!r} needs a name and positive integer points")
        clean[str(rid)] = {"name": name, "points": points}
    return clean


def load_config(env=None):
    env = os.environ if env is None else env
    config = dict(DEFAULTS)
    path = env.get("CAFE_CONFIG_PATH", "").strip()
    candidate = Path(path) if path else Path(__file__).resolve().parent / "cafe.config.json"
    if candidate.is_file():
        data = json.loads(candidate.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{candidate} must contain a JSON object")
        config.update({k: v for k, v in data.items() if k in DEFAULTS})
    elif path:
        raise ValueError(f"CAFE_CONFIG_PATH points to a missing file: {path}")
    for env_key, key in _ENV_KEYS.items():
        if env.get(env_key, "").strip():
            config[key] = env[env_key].strip()
    if env.get("CAFE_PRICE_MULTIPLIER", "").strip():
        config["price_multiplier"] = float(env["CAFE_PRICE_MULTIPLIER"])
    if env.get("CAFE_MENU_JSON", "").strip():
        config["menu"] = json.loads(env["CAFE_MENU_JSON"])
    if env.get("CAFE_REWARDS_JSON", "").strip():
        config["rewards"] = json.loads(env["CAFE_REWARDS_JSON"])
    multiplier = config["price_multiplier"]
    if not isinstance(multiplier, (int, float)) or multiplier <= 0:
        raise ValueError("price_multiplier must be a positive number")
    config["price_multiplier"] = int(multiplier) if float(multiplier).is_integer() else multiplier
    config["menu"] = _validate_menu(config["menu"])
    config["rewards"] = _validate_rewards(config["rewards"])
    for key in ("cafe_name", "currency", "order_prefix"):
        config[key] = str(config[key]).strip() or DEFAULTS[key]
    return config


CONFIG = load_config()
CAFE_NAME = CONFIG["cafe_name"]
CONTACT_PHONE = CONFIG["contact_phone"]
INVITE_LINK = CONFIG["invite_link"]
QR_PATH = CONFIG["qr_path"]
CURRENCY = CONFIG["currency"]
PRICE_MULTIPLIER = CONFIG["price_multiplier"]
ORDER_PREFIX = CONFIG["order_prefix"]
CAFE_MENU = CONFIG["menu"]
REWARDS = CONFIG["rewards"]


def format_money(amount):
    value = float(amount)
    text = f"{int(value):,}" if value.is_integer() else f"{value:,.2f}"
    return f"{text} {CURRENCY}"
