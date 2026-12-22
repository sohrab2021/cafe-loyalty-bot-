# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **Bot Telegram de fidélité pour cafés — auto-hébergé.**
>
> Bot Python pour les programmes de fidélité des cafés. Vous gérez votre serveur, l’hébergement et les données ; le projet ne fournit pas d’hébergement.

## 🔵 Fonctionnalités
- ✅ SQLite pour membres, points, récompenses, notes, paniers et commandes
- ✅ Déploiement Docker Compose avec utilisateur non-root
- ✅ Installateur Termux Android pour les tests
- ✅ Menu produits, panier et commandes
- ✅ Outils administrateur, CRM et diffusion contrôlée
- ✅ Langues : persan, anglais, arabe, russe, chinois, espagnol, français, allemand, turc et hindi

## 🟢 Démarrage rapide (Docker)
1. Installez Docker Engine et Compose.
2. Clonez le dépôt et ouvrez son dossier.
3. Copiez `.env.example` vers `.env`, puis définissez `BOT_TOKEN` et `ADMIN_ID` numérique.
4. Exécutez `bash install.sh`.
5. Consultez les journaux avec `docker compose logs -f bot`.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 Prérequis
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ Variables d’environnement
Obtenez `BOT_TOKEN` auprès de @BotFather. `ADMIN_ID` est l’identifiant Telegram numérique de l’administrateur. Valeurs par défaut : `DB_PATH=data/loyalty.db`, `DEFAULT_LANG=fa`.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 Commandes du bot
Client : `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`. Administrateur : `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`.

## 🟢 Options de déploiement
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

Le coût et la disponibilité dépendent de l’hébergeur et du réseau. Aucun forfait gratuit ne garantit un processus actif 24 h/24.

### Termux (Android)
Installez Termux depuis sa source officielle, clonez le dépôt et lancez `bash install-termux.sh`. Modifiez `.env` avant la seconde exécution. Android peut arrêter le processus ; cette option convient aux tests.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / serveur domestique
Suivez les mêmes étapes Docker. Conservez `./data` sur un stockage persistant et gérez les mises à jour, le pare-feu et les sauvegardes.

### Cloudflare Workers et offres gratuites
L’application utilise le long polling de `python-telegram-bot` (`run_polling`). Ce n’est pas une entrée Cloudflare Worker et le déploiement direct n’est pas possible sans adaptateur webhook. Les offres gratuites peuvent suspendre les processus.

## 🔵 Pourquoi l’auto-hébergement ?
Les données restent sur votre serveur ; vous choisissez l’hébergeur et la politique de sauvegarde. Pour migrer, déplacez `data` après avoir arrêté le bot.

## 🗄️ Compatibilité de la base de données
Le schéma existant est conservé : `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items` et `user_settings` pour la langue. La base existante n’est pas supprimée.

## 🔴 Sécurité et sauvegardes
Ne commitez jamais `.env` et ne partagez pas le token. Le conteneur fonctionne sans privilèges root. Lancez régulièrement `bash scripts/backup.sh` et protégez les sauvegardes contenant des données clients.

## 🟠 Contribuer
Les contributions sont bienvenues ; voir CONTRIBUTING.md.

## 📜 Licence
Licence MIT — voir LICENSE.
