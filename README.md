# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

**A free, self-hosted Telegram loyalty bot for small cafes — anywhere in the world.**

Small cafes often cannot justify a paid loyalty platform, yet paper stamp cards get lost and give the owner no way to recognize regulars. This bot gives a cafe a simple points-and-rewards club inside Telegram, the app many customers already have: customers join with `/start`, see their points and rewards, browse a menu, fill a cart and place an order; the owner adds points, approves redemptions, keeps customer notes and sends announcements. You run it on infrastructure you control, so your customer data stays with you — there is no hosted service and no per-customer fee.

## Mission

To give small, independent businesses everywhere a free and open tool for keeping their regulars, without handing their customer relationships to a platform. It is a modest tool, built and shared in the hope that useful, open software helps people build livelihoods in a freer, more peaceful world.

## Project status — please read before deploying

This is a working bot used by its original cafe, shared as-is under the MIT license. It is **not yet a turnkey product for other cafes**:

- The sample cafe's name, menu, prices (in thousand Toman), rewards, contact phone number, invite link and QR image are still **hardcoded** in `bot.py`, `cart_core.py` and `locales/*.json`. Follow [docs/CUSTOMIZATION.md](docs/CUSTOMIZATION.md) and replace them with your own before inviting customers — otherwise your customers will see another cafe's details.
- Customer-facing welcome, navigation, points, rewards, history, help, cart and checkout messages are localized in 10 languages. Product names and the administrator/CRM screens are currently Persian.
- Points are added manually by the administrator; there is no point-of-sale or payment integration. Orders are recorded as *awaiting payment* and payment is never confirmed by the bot.
- It uses Telegram long polling (`run_polling`), so it needs a host that keeps a process running; it is not a Cloudflare Worker and cannot be deployed as one without a webhook adapter.

Making the cafe identity, menu and currency configurable without editing code is the most valuable next contribution — see [Contributing](#contributing).

## Features

- ✅ SQLite persistence for members, points, redemptions, customer notes, carts and orders — no database server to run
- ✅ Docker Compose deployment with a non-root container user
- ✅ Android Termux installer for testing and personal use
- ✅ Customer menu, shopping cart and order capture, with admin notification on checkout
- ✅ Admin tools for points, rewards, CRM (search, notes, top/inactive customers, CSV export) and confirmed broadcasts
- ✅ Customer-facing language selection: Persian, English, Arabic, Russian, Chinese, Spanish, French, German, Turkish and Hindi

## Quick Start (Docker)

1. Install Docker Engine and the Compose plugin.
2. Clone this repository and enter its directory.
3. Copy `.env.example` to `.env`; set `BOT_TOKEN` (from [@BotFather](https://t.me/BotFather)) and your numeric `ADMIN_ID` (send `/myid` to the bot once it runs, or use a Telegram ID lookup bot).
4. Customize the sample cafe data — see [docs/CUSTOMIZATION.md](docs/CUSTOMIZATION.md).
5. Run `bash install.sh`, then follow logs with `docker compose logs -f bot`.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## Requirements

- Python 3.10+ (the Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended), or Termux on Android for testing
- A Telegram bot token from @BotFather
- The numeric Telegram ID of the administrator

## Environment

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token from @BotFather | required |
| `ADMIN_ID` | Numeric Telegram ID of the administrator | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language for new customers (`fa`, `en`, `ar`, `ru`, `zh`, `es`, `fr`, `de`, `tr`, `hi`); unsupported values fall back to `fa` | `fa` |
| `BOT_UID` / `BOT_GID` | Host user/group IDs the container runs as, so it can write the bind-mounted `./data`; `install.sh` sets these for you | `1000` / `1000` |

Never commit `.env` or share your bot token. `.env` is already covered by `.gitignore` and `.dockerignore`.

## Bot commands

Customer: `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`.
Admin: `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`, `/cancel` (cancels an in-progress CRM action).

## Deployment options

| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

Difficulty, cost and uptime depend on your host and network. No free-tier provider is guaranteed to keep a polling process online 24/7.

### Termux (Android)

Install Termux from its official source, clone this repository, then run `bash install-termux.sh`. Edit `.env` before the second run. Android battery management may stop the process; use this for testing, not guaranteed 24/7 service.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / home server

Use the same Docker steps. Keep `./data` on persistent storage and configure host-level updates, firewall rules and backups.

## Why self-hosted?

Your data remains on your host; you choose the provider, backup policy and retention. There is no hosted SaaS dependency. You can move the `data` directory to another machine, but stop the bot before copying the database.

## Database compatibility

For an existing installation whose database is still named `cafe_club.sqlite3`, stop the bot and run `bash scripts/import-existing-db.sh ./cafe_club.sqlite3` before starting Docker. The script refuses to overwrite an existing destination and uses SQLite's backup API. Keep `DB_PATH=data/loyalty.db` in `.env`. For a native/Termux installation, you may instead keep the old file and set `DB_PATH` to its path.

The existing schema is retained: `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items`, plus `user_settings` for language preferences. Existing SQLite databases are not dropped or recreated. If upgrading an older install, set `DB_PATH` to its existing database file.

## Security and backups

Never commit `.env` or share your bot token. Keep port exposure minimal — the bot needs no inbound ports for polling. The container runs as a non-root user. Back up the SQLite file regularly with `bash scripts/backup.sh`; for a daily backup, schedule it with cron. Protect backup files because they contain customer data. See [SECURITY.md](SECURITY.md) for reporting vulnerabilities.

## Contributing

Contributions from cafes and developers everywhere are welcome — translations, documentation, tests, and especially making the cafe name, menu, currency and contact details configurable. Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md); open an issue to discuss larger changes before writing code.

## License

MIT — see [LICENSE](LICENSE). You may use, modify and share this software, including commercially, under the license terms.
