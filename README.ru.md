# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **Самостоятельно размещаемый Telegram-бот программы лояльности кафе.**
>
> Python-бот Telegram для программ лояльности кафе. Сервер, размещение и данные клиентов контролируете вы; проект не предоставляет хостинг.

## 🔵 Возможности
- ✅ SQLite для участников, баллов, наград, заметок, корзин и заказов
- ✅ Развёртывание Docker Compose с непривилегированным пользователем
- ✅ Установщик Termux для Android для тестирования
- ✅ Меню, корзина и оформление заказов
- ✅ Инструменты администратора: баллы, награды, CRM и рассылки
- ✅ Языки клиентов: персидский, английский, арабский, русский, китайский, испанский, французский, немецкий, турецкий и хинди

## 🟢 Быстрый запуск (Docker)
1. Установите Docker Engine и Compose.
2. Клонируйте репозиторий.
3. Скопируйте `.env.example` в `.env`, задайте `BOT_TOKEN` и числовой `ADMIN_ID`.
4. Выполните `bash install.sh`.
5. Просматривайте логи: `docker compose logs -f bot`.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 Требования
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ Переменные окружения
`BOT_TOKEN` получите у @BotFather. `ADMIN_ID` — числовой Telegram ID администратора. По умолчанию `DB_PATH=data/loyalty.db`, `DEFAULT_LANG=fa`.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 Команды бота
Клиент: `/start`, `/points`, `/rewards`, `/history`, `/myid`, `/help`, `/language`. Администратор: `/crm`, `/addpoints`, `/members`, `/pending`, `/approve`, `/reject`, `/broadcast`, `/confirmbroadcast`, `/cancelbroadcast`.

## 🟢 Варианты развёртывания
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

Стоимость и доступность зависят от хостинга и сети. Бесплатный тариф не гарантирует круглосуточную работу процесса.

### Termux (Android)
Установите Termux из официального источника, клонируйте репозиторий и выполните `bash install-termux.sh`. Отредактируйте `.env` перед повторным запуском. Android может остановить процесс; используйте этот вариант для тестов, а не для гарантированной работы 24/7.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / домашний сервер
Используйте те же шаги Docker. Храните `./data` на постоянном диске и самостоятельно настраивайте обновления, firewall и резервное копирование.

### Cloudflare Workers и бесплатные тарифы
Текущая версия использует long polling (`run_polling`) библиотеки `python-telegram-bot`. Это не Worker entrypoint, поэтому прямое развёртывание в Cloudflare Workers невозможно без webhook-адаптера. Бесплатные тарифы могут приостанавливать фоновые процессы.

## 🔵 Зачем самостоятельный хостинг?
Данные остаются на вашем сервере; вы выбираете провайдера и политику резервного копирования. Для переноса скопируйте каталог `data`, предварительно остановив бота.

## 🗄️ Совместимость базы данных
Существующая схема сохраняется: `members`, `transactions`, `redemptions`, `customer_notes`, `cart_items`, `orders`, `order_items` и `user_settings` для языка. Существующая БД не удаляется.

## 🔴 Безопасность и резервные копии
Не добавляйте `.env` в Git и никому не передавайте токен. Контейнер работает не от root. Регулярно создавайте резервные копии командой `bash scripts/backup.sh`; защищайте файлы резервных копий с данными клиентов.

## 🟠 Участие
Вклад приветствуется; см. CONTRIBUTING.md.

## 📜 Лицензия
Лицензия MIT — см. LICENSE.
