# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **Self-hosted Telegram loyalty bot for cafes.**
>
> A Python Telegram bot for cafe loyalty programs. You run it on infrastructure you control; the project does not host your bot or store your customer data.

> Translation status: welcome, main navigation, points, reward headings, history, help, customer cart and checkout messages are localized in all 10 supported languages. Product catalog labels and administrator/CRM screens remain Persian.

## 🔵 Features
- ✅ SQLite persistence for members, points, redemptions, customer notes, carts and orders
- ✅ Docker Compose deployment with a non-root container user
- ✅ Android Termux installer for testing and personal use
- ✅ Customer menu, shopping cart and order capture
- ✅ Admin tools for points, rewards, CRM and controlled broadcasts
- ✅ Customer-facing language selection: Persian, English, Arabic, Russian, Chinese, Spanish, French, German, Turkish and Hindi

## 🟢 Quick Start (Docker)
1. Install Docker Engine and the Compose plugin.
2. Clone this repository and enter its directory.
3. Copy `.env.example` to `.env`; set `BOT_TOKEN` and numeric `ADMIN_ID`.
4. Run `bash install.sh`.
5. Follow logs with `docker compose logs -f bot`.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 Requirements
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ Environment
`BOT_TOKEN` is obtained from @BotFather. `ADMIN_ID` is the administrator's numeric Telegram ID. `DB_PATH` defaults to `data/loyalty.db`. `DEFAULT_LANG` defaults to `fa`.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 Bot Commands
Customer: `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`. Admin: `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`.

## 🟢 Deployment options
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

Difficulty / cost / uptime depend on your host and network. No free-tier provider is guaranteed to keep a polling process online 24/7.

### Termux (Android)
Install Termux from its official source, clone this repository, then run `bash install-termux.sh`. Edit `.env` before the second run. Android battery management may stop the process; use this for testing, not guaranteed 24/7 service.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / Home Server
Use the same Docker steps. Keep `./data` on persistent storage and configure host-level updates, firewall rules and backups.

### Cloudflare Workers and free cloud tiers
The current application uses python-telegram-bot long polling (`run_polling`). It is not a Cloudflare Worker entrypoint and cannot be deployed directly as a Worker. A webhook-specific adapter is required. Other free tiers may sleep, limit background processes or change their terms; verify support for persistent polling before choosing one.

## 🔵 Why Self-Hosted?
Your data remains on your host; you choose the provider, backup policy and retention. There is no hosted SaaS dependency. You can move the `data` directory to another machine, but stop the bot before copying the database.

## 🗄️ Database compatibility

For an existing installation whose database is still named `cafe_club.sqlite3`, stop the bot and run `bash scripts/import-existing-db.sh ./cafe_club.sqlite3` before starting Docker. The script refuses to overwrite an existing destination and uses SQLite's backup API. Keep `DB_PATH=data/loyalty.db` in `.env`. For a native/Termux installation, you may instead keep the old file and set `DB_PATH` to its path.

The existing schema is retained: `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items`, plus `user_settings` for language preferences. Existing SQLite databases are not dropped or recreated. If upgrading an older install, set `DB_PATH` to its existing database file.

## 🔴 Security and backups
Never commit `.env` or share your bot token. Keep port exposure minimal. The container runs as a non-root user. Back up the SQLite file regularly with `bash scripts/backup.sh`; for a daily backup, schedule it with cron. Protect backup files because they contain customer data.

## 🟠 Contributing
Contributions are welcome; see CONTRIBUTING.md.

## 📜 License
MIT — see LICENSE.
