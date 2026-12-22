# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **ربات تلگرام باشگاه مشتریان کافه — خودمیزبان.**
>
> ربات پایتونی تلگرام برای برنامه وفاداری کافه. میزبانی، سرور و داده‌های مشتریان در اختیار خود شماست؛ این پروژه سرویس میزبانی ارائه نمی‌کند.

## 🔵 ویژگی‌ها
- ✅ ذخیره‌سازی SQLite برای اعضا، امتیازها، جوایز، یادداشت مشتری، سبد خرید و سفارش‌ها
- ✅ استقرار با Docker Compose و اجرای کانتینر با کاربر غیرروت
- ✅ اسکریپت نصب Termux اندروید برای آزمایش و استفاده شخصی
- ✅ منوی محصولات، سبد خرید و ثبت سفارش
- ✅ ابزارهای مدیر برای امتیاز، جوایز، CRM و ارسال همگانی کنترل‌شده
- ✅ انتخاب زبان مشتری: فارسی، انگلیسی، عربی، روسی، چینی، اسپانیایی، فرانسوی، آلمانی، ترکی و هندی

## 🟢 شروع سریع (Docker)
۱. Docker Engine و افزونه Compose را نصب کنید.
۲. مخزن را Clone و وارد پوشه آن شوید.
۳. از `.env.example` یک فایل `.env` بسازید و `BOT_TOKEN` و `ADMIN_ID` عددی را تنظیم کنید.
۴. دستور `bash install.sh` را اجرا کنید.
۵. برای مشاهده گزارش اجرا کنید: `docker compose logs -f bot`.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 پیش‌نیازها
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ متغیرهای محیطی
`BOT_TOKEN` از @BotFather دریافت می‌شود. `ADMIN_ID` شناسه عددی مدیر تلگرام است. مقدار پیش‌فرض `DB_PATH` برابر `data/loyalty.db` و `DEFAULT_LANG` برابر `fa` است.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 دستورات ربات
مشتری: `/start`، `/points`، `/rewards`، `/history`، `/myid`، `/help`، `/language`. مدیر: `/crm`، `/addpoints`، `/members`، `/pending`، `/approve`، `/reject`، `/broadcast`، `/confirmbroadcast`، `/cancelbroadcast`.

## 🟢 روش‌های استقرار
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

هزینه، پایداری و دشواری به میزبان و اینترنت شما بستگی دارد. هیچ پلن رایگانی تضمین اجرای ۲۴ساعته فرایند ربات را نمی‌دهد.

### Termux (اندروید)
Termux را از منبع رسمی نصب کنید، مخزن را Clone کنید و `bash install-termux.sh` را اجرا کنید. فایل `.env` را ویرایش و سپس اسکریپت را دوباره اجرا کنید. مدیریت باتری اندروید ممکن است برنامه را متوقف کند؛ این روش برای آزمایش است، نه سرویس تضمینی ۲۴ساعته.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / رزبری‌پای / سرور خانگی
همان مراحل Docker را انجام دهید. پوشه `./data` باید روی فضای پایدار باشد. به‌روزرسانی سیستم، فایروال و پشتیبان‌گیری را در سطح میزبان مدیریت کنید.

### Cloudflare Workers و پلن‌های ابری رایگان
نسخه فعلی از long polling در `python-telegram-bot` و `run_polling` استفاده می‌کند؛ ورودی Worker کلادفلر نیست و مستقیم روی Workers اجرا نمی‌شود. برای آن به آداپتور مبتنی بر webhook نیاز است. پلن‌های رایگان دیگر ممکن است برنامه را بخوابانند یا اجرای پس‌زمینه را محدود کنند؛ پشتیبانی از polling پایدار را بررسی کنید.

## 🔵 چرا خودمیزبان؟
اطلاعات روی میزبان خودتان می‌ماند و ارائه‌دهنده، سیاست نگهداری و پشتیبان‌گیری را خودتان انتخاب می‌کنید. وابستگی به SaaS میزبانی‌شده ندارید. برای انتقال، پوشه `data` را منتقل کنید؛ پیش از کپی دیتابیس، ربات را متوقف کنید.

## 🗄️ سازگاری دیتابیس

اگر نصب قبلی شما دیتابیس `cafe_club.sqlite3` دارد، ابتدا ربات را متوقف کنید و پیش از اجرای Docker دستور `bash scripts/import-existing-db.sh ./cafe_club.sqlite3` را اجرا کنید. اسکریپت مقصد موجود را بازنویسی نمی‌کند و از API پشتیبان‌گیری SQLite استفاده می‌کند. در `.env` مقدار `DB_PATH=data/loyalty.db` را نگه دارید. در نصب مستقیم یا Termux می‌توانید فایل قبلی را نگه دارید و `DB_PATH` را به مسیر همان فایل تنظیم کنید.

ساختار موجود حفظ شده است: `members`، `transactions`، `redemptions`، `customer_notes`، `cart_items`، `orders`، `order_items` و جدول `user_settings` برای زبان. دیتابیس قبلی حذف یا بازسازی نمی‌شود. هنگام ارتقا، `DB_PATH` را روی فایل دیتابیس قبلی تنظیم کنید.

## 🔴 امنیت و پشتیبان‌گیری
فایل `.env` را در Git قرار ندهید و توکن ربات را به اشتراک نگذارید. دسترسی شبکه را محدود کنید. کانتینر با کاربر غیرروت اجرا می‌شود. با `bash scripts/backup.sh` مرتب نسخه پشتیبان بگیرید؛ برای پشتیبان روزانه از cron استفاده کنید. فایل پشتیبان شامل اطلاعات مشتریان است و باید محافظت شود.

## 🟠 مشارکت
مشارکت آزاد است؛ راهنمای CONTRIBUTING.md را بخوانید.

## 📜 مجوز
مجوز MIT؛ فایل LICENSE را ببینید.
