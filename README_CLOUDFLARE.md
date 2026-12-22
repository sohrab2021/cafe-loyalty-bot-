# مهاجرت ربات کافه King به Cloudflare Workers

این شاخه نسخهٔ مهاجرتی MVP است. ربات از Telegram Webhook، Python Workers و Cloudflare D1 استفاده می‌کند؛ فایل SQLite محلی و polling در مسیر Worker استفاده نمی‌شوند.

## معماری
- `src/entry.py`: ورودی HTTP؛ فقط POST تلگرام را با هدر `X-Telegram-Bot-Api-Secret-Token` می‌پذیرد.
- `src/bot.py`: هندلرهای EdgeBot.
- `src/db.py`: دسترسی async به D1 با prepared statements و bind.
- `src/domain.py`: منوی کافه و اعتبارسنجی مستقل از Runtime.
- `migrations/0001_initial.sql`: جداول اعضا، تراکنش‌ها، جوایز، CRM، سبد، سفارش و پردازش webhook.
- `src/messages/fa.json` و `en.json`: ترجمه‌های پایه؛ انتخاب زبان هنوز به UI متصل نشده است.

## نکتهٔ مهم دربارهٔ داده‌های قبلی
فایل `cafe_club.sqlite3` و داده‌های محلی از GitHub قابل دسترسی نیستند و این شاخه آن‌ها را خودکار منتقل نمی‌کند. پیش از استفادهٔ واقعی، از SQLite نسخهٔ پشتیبان بگیرید و داده‌ها را با یک اسکریپت import کنترل‌شده به D1 منتقل کنید. ساختار D1 برای نگهداری داده‌های اصلی فعلی توسعه یافته است.

## پیش‌نیازها
- حساب Cloudflare با دسترسی Workers و D1
- Node.js 22+، `npx` و `uv`
- توکن Telegram Bot و شناسه عددی مدیر

## ایجاد D1 و اعمال migration
```bash
npx wrangler login
npx wrangler d1 create cafe-loyalty-db
```

شناسه UUID دیتابیس را در `wrangler.toml` جایگزین مقدار نمونهٔ `database_id` کنید؛ مقدار نمونه برای deploy واقعی معتبر نیست.

```bash
npx wrangler d1 migrations apply cafe-loyalty-db --remote
```

برای اجرای محلی از `--local` استفاده کنید.

## تنظیم Secrets
توکن، شناسه مدیر و secret وب‌هوک هرگز در کد یا فایل TOML قرار نمی‌گیرند:

```bash
npx wrangler secret put BOT_TOKEN
npx wrangler secret put ADMIN_ID
npx wrangler secret put WEBHOOK_TOKEN
```

`WEBHOOK_TOKEN` باید یک رشته تصادفی قوی باشد؛ همان مقدار فقط هنگام تنظیم Webhook تلگرام استفاده می‌شود. آن را با `BOT_TOKEN` یکی نکنید.

## نصب و تست محلی
```bash
uv sync --all-groups
uv run pytest -q
uv run pywrangler dev
```

## Dry-run و Deploy
```bash
npx wrangler deploy --dry-run
npx wrangler deploy
```

پس از deploy، آدرس Worker را یادداشت کنید. وب‌هوک را با secret token تنظیم کنید:

```bash
curl -X POST "https://api.telegram.org/bot<BOT_TOKEN>/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://<WORKER_SUBDOMAIN>.workers.dev","secret_token":"<WEBHOOK_TOKEN>","allowed_updates":["message","callback_query"]}'
```

برای بررسی:
```bash
curl "https://api.telegram.org/bot<BOT_TOKEN>/getWebhookInfo"
npx wrangler tail
```

## قابلیت‌ها و محدودیت‌های MVP مهاجرت
- پیاده‌سازی شده: عضویت، مشاهده امتیاز، تاریخچه، ثبت امتیاز مدیر، درخواست جایزه، تأیید/رد جایزه، منو، سبد خرید، ثبت سفارش و گزارش ساده CRM.
- داده‌های پایدار: D1؛ تراکنش‌های امتیاز دارای `event_id` یکتا هستند و ثبت درخواست/تأیید جایزه با SQL شرطی و batch اتمیک محافظت می‌شود.
- پردازش Webhook: شناسه `update_id` در جدول `processed_updates` ثبت می‌شود؛ خطای handler باعث آزاد شدن claim می‌شود و claim قدیمی پس از ۵ دقیقه قابل بازیابی است.
- هنوز منتقل نشده: پخش همگانی متن/عکس/ویدئو، خروجی CSV و پروفایل کامل CRM/یادداشت از نسخهٔ polling. این قابلیت‌ها به دلیل وابستگی به ذخیره‌سازی state و ارسال رسانه باید جداگانه منتقل و تست شوند.
- QR تصویر و ارسال فایل محلی نیز در Workers در این نسخه استفاده نمی‌شوند.
- پرداخت آنلاین وجود ندارد؛ ثبت سفارش به معنی پرداخت یا تأیید وجه نیست.

## امنیت
- از `wrangler secret put` استفاده کنید؛ هیچ secret را در GitHub commit نکنید.
- endpoint عمومی GET فقط health-check می‌دهد؛ درخواست POST بدون هدر معتبر رد می‌شود.
- پیام‌های تکراری با `update_id` کنترل می‌شوند؛ عملیات امتیاز/جایزه/سفارش نیز کلید idempotency دارند.
- برای تولید، توکن BotFather را در صورت افشا revoke و جایگزین کنید.
- اطلاعات شخصی مشتریان و خروجی‌های CRM را محرمانه نگه دارید.

## سهمیه‌ها و ریسک‌های عملیاتی
- Workers Free: سقف ۱۰۰٬۰۰۰ درخواست روزانه و ۱۰ میلی‌ثانیه CPU برای هر درخواست؛ پردازش دسته‌ای و پخش همگانی نباید در یک invocation طولانی اجرا شود.
- D1 Free: روزانه ۵ میلیون ردیف خواندن و ۱۰۰٬۰۰۰ ردیف نوشتن؛ عبور از سهمیه باعث خطای Query تا reset روزانه می‌شود.
- EdgeBot نسخهٔ ۰٫۳٫۰ در PyPI با وضعیت Beta و یک maintainer منتشر شده است؛ قبل از دادهٔ واقعی باید نسخه و API آن بازبینی و pin باقی بماند.
- اجرای Dry-run در CI صحت bundle و تنظیم Wrangler را بررسی می‌کند، اما جایگزین تست end-to-end با Webhook واقعی، D1 واقعی و Telegram نیست.

## انتقال داده از SQLite قدیمی

فایل SQLite روی دستگاه/سرور شماست و در مخزن GitHub وجود ندارد؛ بنابراین دادهٔ کافی برای اجرای import واقعی در این مرحله ندارم. پس از تهیهٔ backup، روی همان دستگاهی که فایل دیتابیس قدیمی در دسترس است اجرا کنید:

```bash
python scripts/export_legacy_sqlite.py /path/to/cafe_club.sqlite3
npx wrangler d1 execute cafe-loyalty-db --remote --file=legacy_import.sql
```

خروجی `legacy_import.sql` شامل اطلاعات شخصی مشتریان است؛ فقط محلی نگه دارید، آن را در GitHub commit نکنید و پس از اطمینان از صحت انتقال به‌صورت امن حذف کنید. اسکریپت داده‌های موجود در جدول‌های مشترک را با `INSERT OR IGNORE` صادر می‌کند و ستون‌های جدید مانند `language`، `event_id` و فیلدهای تصمیم‌گیری جایزه را به مقدار پیش‌فرض می‌سپارد. ابتدا روی دیتابیس آزمایشی اجرا و تعداد رکوردها و مانده امتیازها را تطبیق دهید.
