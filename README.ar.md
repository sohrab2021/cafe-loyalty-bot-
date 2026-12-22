# 🍵 Cafe Loyalty Bot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org) [![Docker](https://img.shields.io/badge/Docker-Self--Hosted-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com) [![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE) [![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org) [![Languages](https://img.shields.io/badge/Languages-10-green?style=for-the-badge)](locales/)

🇬🇧 [English](README.md) | 🇮🇷 [فارسی](README.fa.md) | 🇸🇦 [العربية](README.ar.md) | 🇷🇺 [Русский](README.ru.md) | 🇨🇳 [中文](README.zh.md) | 🇪🇸 [Español](README.es.md) | 🇫🇷 [Français](README.fr.md) | 🇩🇪 [Deutsch](README.de.md) | 🇹🇷 [Türkçe](README.tr.md) | 🇮🇳 [हिन्दी](README.hi.md)

> 🔵 **روبوت تيليجرام لولاء العملاء — استضافة ذاتية.**
>
> روبوت بايثون لبرامج ولاء المقاهي. أنت تدير الخادم والاستضافة وبيانات العملاء بنفسك؛ لا يوفر المشروع استضافة.

## 🔵 الميزات
- ✅ SQLite للأعضاء والنقاط والمكافآت وملاحظات العملاء والسلة والطلبات
- ✅ Docker Compose مع تشغيل الحاوية بمستخدم غير root
- ✅ مثبّت Termux لأندرويد للاختبار والاستخدام الشخصي
- ✅ قائمة المنتجات وسلة التسوق وتسجيل الطلبات
- ✅ أدوات المدير للنقاط والمكافآت وإدارة العملاء والبث المنضبط
- ✅ اختيار لغة العميل: الفارسية والإنجليزية والعربية والروسية والصينية والإسبانية والفرنسية والألمانية والتركية والهندية

## 🟢 البدء السريع (Docker)
١. ثبّت Docker Engine وملحق Compose.
٢. استنسخ المستودع وادخل إلى مجلده.
٣. انسخ `.env.example` إلى `.env` واضبط `BOT_TOKEN` و`ADMIN_ID` الرقمي.
٤. نفّذ `bash install.sh`.
٥. راقب السجلات عبر `docker compose logs -f bot`.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
cp .env.example .env
# Edit .env: BOT_TOKEN and ADMIN_ID are required
nano .env
bash install.sh
```

## 🟡 المتطلبات
- Python 3.10+ (Docker image uses Python 3.12)
- Docker Engine + Compose plugin (recommended)
- Telegram bot token from @BotFather
- Numeric Telegram administrator ID

## ⚙️ متغيرات البيئة
احصل على `BOT_TOKEN` من @BotFather. `ADMIN_ID` هو رقم Telegram للمدير. القيمة الافتراضية لـ `DB_PATH` هي `data/loyalty.db` ولـ `DEFAULT_LANG` هي `fa`.

| Variable | Purpose | Default |
|---|---|---|
| `BOT_TOKEN` | Telegram bot token | required |
| `ADMIN_ID` | Numeric admin user ID | required |
| `DB_PATH` | SQLite database file | `data/loyalty.db` |
| `DEFAULT_LANG` | Initial language | `fa` |

## 🟣 أوامر الروبوت
العميل: `/start` و`/points` و`/rewards` و`/history` و`/myid` و`/help` و`/language`. المدير: `/crm` و`/addpoints` و`/members` و`/pending` و`/approve` و`/reject` و`/broadcast` و`/confirmbroadcast` و`/cancelbroadcast`.

## 🟢 خيارات النشر
| Method | Difficulty | Cost | Availability | Best for |
|---|---:|---|---|---|
| Docker on VPS | ⭐⭐ | Paid host | Depends on provider | Production |
| Termux on Android | ⭐ | Free app; phone/data costs | Limited; Android may stop it | Testing |
| Raspberry Pi / home server | ⭐⭐ | Hardware + electricity | Depends on home internet/power | Home hosting |
| Cloud free tiers | ⭐⭐⭐ | May have free quota | Sleep/process limits may apply | Experiments |

تعتمد التكلفة والتوفر والصعوبة على المضيف والشبكة. لا توجد خطة مجانية تضمن التشغيل المتواصل 24/7.

### Termux (Android)
ثبّت Termux من مصدره الرسمي، واستنسخ المستودع، ثم نفّذ `bash install-termux.sh`. عدّل `.env` قبل التشغيل الثاني. قد توقف إدارة البطارية التطبيق؛ استخدم هذا الخيار للاختبار وليس لخدمة مضمونة على مدار الساعة.

```bash
git clone https://github.com/sohrab2021/cafe-loyalty-bot-.git
cd cafe-loyalty-bot-
bash install-termux.sh
# Edit .env, then run bash install-termux.sh again
```

### VPS / Raspberry Pi / خادم منزلي
اتبع خطوات Docker نفسها. احتفظ بالمجلد `./data` على تخزين دائم، وأدر تحديثات النظام والجدار الناري والنسخ الاحتياطية.

### Cloudflare Workers والخطط المجانية
يستخدم التطبيق الحالي long polling عبر `python-telegram-bot` و`run_polling`. ليس مدخلاً لـ Cloudflare Worker ولا يعمل مباشرة على Workers؛ يلزم محول webhook. قد توقف الخطط المجانية العمليات الخلفية؛ تحقق من دعم polling المستمر.

## 🔵 لماذا الاستضافة الذاتية؟
تبقى البيانات على خادمك وتتحكم بالمزود والنسخ والاحتفاظ. لا توجد خدمة SaaS مستضافة مطلوبة. يمكنك نقل مجلد `data` إلى جهاز آخر بعد إيقاف الروبوت.

## 🗄️ توافق قاعدة البيانات
يتم الحفاظ على الجداول الحالية: `members` و`transactions` و`redemptions` و`customer_notes` و`cart_items` و`orders` و`order_items`، بالإضافة إلى `user_settings` للغة. لا تُحذف قاعدة البيانات القديمة.

## 🔴 الأمان والنسخ الاحتياطي
لا ترفع `.env` إلى Git ولا تشارك رمز الروبوت. شغّل الحاوية كمستخدم غير root، وقلّل المنافذ المكشوفة. أنشئ نسخاً احتياطية بانتظام عبر `bash scripts/backup.sh`، واحمِ ملفات النسخ لأنها تحتوي على بيانات العملاء.

## 🟠 المساهمة
المساهمات مرحب بها؛ راجع CONTRIBUTING.md.

## 📜 الترخيص
ترخيص MIT — راجع LICENSE.
