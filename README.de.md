# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **Telegram-Treueprogramm-Bot für Cafés — selbst gehostet.**
>
> Ein Python-Telegram-Bot für Treueprogramme in Cafés. Server, Hosting und Kundendaten verwaltest du selbst; dieses Projekt bietet kein Hosting an.

## 🔵 Funktionen
- ✅ SQLite für Mitglieder, Punkte, Prämien, Notizen, Warenkörbe und Bestellungen
- ✅ Docker-Compose-Deployment mit nicht privilegiertem Container-Benutzer
- ✅ Termux-Installer für Android zum Testen
- ✅ Produktmenü, Warenkorb und Bestellerfassung
- ✅ Admin-Werkzeuge für Punkte, Prämien, CRM und kontrollierte Rundnachrichten
- ✅ Kundensprachen: Persisch, Englisch, Arabisch, Russisch, Chinesisch, Spanisch, Französisch, Deutsch, Türkisch und Hindi

## 🟢 Schnellstart (Docker)
1. Docker Engine und Compose installieren.
2. Repository klonen und Verzeichnis öffnen.
3. `.env.example` nach `.env` kopieren und `BOT_TOKEN` sowie numerische `ADMIN_ID` setzen.
4. `bash install.sh` ausführen.
5. Logs mit `docker compose logs -f bot` ansehen.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 Voraussetzungen
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ Umgebungsvariablen
`BOT_TOKEN` erhältst du bei @BotFather. `ADMIN_ID` ist die numerische Telegram-ID des Administrators. Standardwerte: `DB_PATH=data/loyalty.db`, `DEFAULT_LANG=fa`.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 Bot-Befehle
Kunde: `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`. Admin: `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`.

## 🟢 Deployment-Optionen
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

Kosten und Verfügbarkeit hängen von Host und Netzwerk ab. Kein kostenloser Tarif garantiert einen 24/7-Hintergrundprozess.

### Termux (Android)
Termux aus offizieller Quelle installieren, Repository klonen und `bash install-termux.sh` ausführen. Vor dem zweiten Start `.env` bearbeiten. Android kann den Prozess beenden; daher nur für Tests verwenden.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / Heimserver
Dieselben Docker-Schritte verwenden. `./data` auf dauerhaftem Speicher ablegen und Updates, Firewall sowie Backups selbst verwalten.

### Cloudflare Workers und kostenlose Tarife
Die aktuelle Anwendung nutzt Long Polling von `python-telegram-bot` (`run_polling`). Sie ist kein Cloudflare-Worker-Einstiegspunkt und benötigt für Workers einen Webhook-Adapter. Kostenlose Tarife können Hintergrundprozesse pausieren.

## 🔵 Warum selbst hosten?
Deine Daten bleiben auf deinem Server. Anbieter und Backup-Regeln bestimmst du selbst. Zum Umzug `data` nach dem Stoppen des Bots übertragen.

## 🗄️ Datenbank-Kompatibilität
Das bestehende Schema bleibt erhalten: `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items` und `user_settings` für die Sprache. Die vorhandene Datenbank wird nicht gelöscht.

## 🔴 Sicherheit und Backups
`.env` niemals committen und den Bot-Token nicht teilen. Der Container läuft ohne Root-Rechte. Regelmäßig `bash scripts/backup.sh` ausführen und Sicherungen mit Kundendaten schützen.

## 🟠 Mitwirken
Beiträge sind willkommen; siehe CONTRIBUTING.md.

## 📜 Lizenz
MIT-Lizenz — siehe LICENSE.
