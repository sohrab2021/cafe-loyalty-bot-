"""Telegram update handlers for the Cloudflare Worker runtime."""
from edgebot import Bot, Context, InlineKeyboard
import asyncio
import csv
import io
from .telegram_api import send_text as telegram_send_text, copy_message as telegram_copy_message
from . import db
from .domain import CAFE_MENU, REWARDS, parse_addpoints, get_product, format_toman
from .i18n import get_message


def _uid(ctx):
    user = ctx.from_user or {}
    return int(user.get("id", 0))


def _name(ctx):
    user = ctx.from_user or {}
    return user.get("first_name") or user.get("username") or "دوست"


def _admin(ctx):
    try:
        return _uid(ctx) == int(ctx.env.ADMIN_ID)
    except (AttributeError, TypeError, ValueError):
        return False


def _event(ctx, action):
    # Telegram message_id/callback_query_id are stable across retries.
    unique = getattr(ctx, "update_id", None) or getattr(ctx, "callback_query_id", None) or getattr(ctx, "message_id", None)
    if unique is None:
        unique = f"{getattr(ctx, 'chat_id', 0)}:{getattr(ctx, 'text', '')}:{action}"
    return f"tg:{unique}:{action}"[:180]


def _keyboard(rows):
    kb = InlineKeyboard()
    for row in rows:
        for index, (label, data) in enumerate(row):
            kb.button(label, callback_data=data)
        if row:
            kb.row()
    return kb.build()


def main_menu(is_admin=False):
    rows = [
        [("🍔 غذا و ساندویچ", "menu:food"), ("🍕 پیتزا", "menu:pizza")],
        [("☕ گرم", "menu:hot"), ("🥤 خنک", "menu:cold")],
        [("⭐ امتیاز من", "points"), ("🎁 جوایز", "rewards")],
        [("📜 سابقه امتیاز", "history"), ("🆔 شناسه من", "myid")],
        [("📲 دعوت دوستان", "invite"), ("🛒 سبد خرید", "cart:show")],
        [("🌐 فارسی", "lang:fa"), ("English", "lang:en")],
    ]
    if is_admin:
        rows.append([("👥 گزارش مدیریت", "crm:stats"), ("⏳ درخواست‌ها", "admin:pending")])
    return _keyboard(rows)


def build_bot(token):
    bot = Bot(token)

    @bot.on_command("/start")
    async def start(ctx: Context):
        user = ctx.from_user or {}
        member = await db.ensure_member(ctx.env, _uid(ctx), user.get("first_name", ""), user.get("username", ""))
        lang = member.get("language", "fa")
        await ctx.reply(
            get_message("welcome", lang, name=_name(ctx)),
            reply_markup=main_menu(_admin(ctx)),
        )

    @bot.on_command("/language")
    async def language(ctx: Context):
        await ctx.reply("زبان را انتخاب کنید / Choose your language:", reply_markup=_keyboard([
            [("فارسی", "lang:fa"), ("English", "lang:en")]
        ]))

    @bot.on_command("/myid")
    async def myid(ctx: Context):
        await ctx.reply(f"شناسه عددی تلگرام شما: {_uid(ctx)}")

    @bot.on_command("/points")
    async def points(ctx: Context):
        member = await db.get_user(ctx.env, _uid(ctx))
        lang = (member or {}).get("language", "fa")
        await ctx.reply(get_message("points", lang, points=await db.get_balance(ctx.env, _uid(ctx))))

    @bot.on_command("/history")
    async def history(ctx: Context):
        rows = await db.get_transactions(ctx.env, _uid(ctx), 10)
        if not rows:
            await ctx.reply("هنوز تراکنش امتیازی ثبت نشده است.")
            return
        lines = ["📜 آخرین تراکنش‌های امتیاز:"]
        lines.extend(f"{int(r['points']):+d} — {r.get('note') or 'بدون توضیح'}" for r in rows)
        await ctx.reply("\n".join(lines)[:3900])

    @bot.on_command("/rewards")
    async def rewards(ctx: Context):
        lines = ["🎁 جوایز باشگاه:"]
        rows = []
        for rid, reward in REWARDS.items():
            lines.append(f"{rid}. {reward['name']} — {reward['points']} امتیاز")
            rows.append([(f"درخواست {reward['name']}", f"redeem:{rid}")])
        await ctx.reply("\n".join(lines), reply_markup=_keyboard(rows))

    @bot.on_command("/help")
    async def help_cmd(ctx: Context):
        text = "/start /points /rewards /history /myid /language /help"
        if _admin(ctx):
            text += "\nفرمان‌های مدیر:\n/addpoints USER_ID POINTS توضیح\n/members\n/pending\n/approve ID\n/reject ID\n/crm\n/customer USER_ID\n/note USER_ID متن\n/top\n/inactive\n/exportcsv [OFFSET]\n/broadcast متن\n/confirmbroadcast [OFFSET]\n/cancelbroadcast"
        await ctx.reply(text)

    @bot.on_command("/addpoints")
    async def addpoints(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        raw = (ctx.text or "").split(maxsplit=1)
        try:
            target, amount, note = parse_addpoints(raw[1] if len(raw) > 1 else "")
            result = await db.add_points(
                ctx.env, target, amount, note, _uid(ctx), _event(ctx, "addpoints")
            )
            state = "ثبت شد" if result["inserted"] else "این پیام قبلاً پردازش شده است"
            await ctx.reply(f"{state}: {amount:+d} امتیاز برای {target}. موجودی: {result['balance']}")
        except ValueError as exc:
            await ctx.reply(str(exc))
        except Exception:
            await ctx.reply("خطا در ثبت امتیاز؛ عملیات را دوباره بررسی کنید.")

    @bot.on_command("/members")
    async def members(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        row = await db.first(ctx.env, "SELECT COUNT(*) AS n FROM members")
        await ctx.reply(f"👥 تعداد اعضای ثبت‌شده: {int(row['n'])}")


    @bot.on_command("/customer")
    async def customer(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        parts = (ctx.text or "").split()
        if len(parts) != 2 or not parts[1].isdigit():
            await ctx.reply("روش استفاده: /customer USER_ID")
            return
        profile = await db.get_customer_profile(ctx.env, int(parts[1]))
        if not profile:
            await ctx.reply("مشتری پیدا نشد.")
            return
        username = "@" + profile["username"] if profile.get("username") else "ندارد"
        lines = [
            "👤 پروفایل مشتری", f"شناسه: {profile['user_id']}",
            f"نام: {profile.get('first_name') or 'ثبت نشده'}",
            f"نام کاربری: {username}", f"عضویت: {profile.get('joined_at')}",
            f"⭐ موجودی: {profile['balance']}", "", "📜 تراکنش‌ها:",
        ]
        lines.extend(f"• {int(x['points']):+d} | {x.get('note') or 'بدون توضیح'}" for x in profile["transactions"])
        lines.extend(["", "🎁 جوایز:"])
        lines.extend(f"• {x['reward_name']} | {x['points']} | {x['status']}" for x in profile["redemptions"])
        lines.extend(["", "📝 یادداشت‌ها:"])
        lines.extend(f"• {x['created_at']}: {x['note']}" for x in profile["notes"])
        await ctx.reply("\n".join(lines)[:3900])

    @bot.on_command("/note")
    async def note(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        parts = (ctx.text or "").split(maxsplit=2)
        if len(parts) < 3 or not parts[1].isdigit() or not parts[2].strip():
            await ctx.reply("روش استفاده: /note USER_ID متن یادداشت")
            return
        try:
            await db.add_customer_note(ctx.env, int(parts[1]), _uid(ctx), parts[2])
            await ctx.reply("✅ یادداشت مشتری ثبت شد.")
        except ValueError as exc:
            await ctx.reply(str(exc))

    @bot.on_command("/top")
    async def top_members(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        rows = await db.get_top_members(ctx.env, 10)
        lines = ["⭐ ۱۰ مشتری با بیشترین امتیاز"]
        lines.extend(f"• {r['first_name'] or 'بدون نام'} | @{r['username'] or 'ندارد'} | {r['user_id']} | {r['balance']} امتیاز" for r in rows)
        await ctx.reply("\n".join(lines)[:3900])

    @bot.on_command("/inactive")
    async def inactive_members(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        rows = await db.get_inactive_members(ctx.env, 30, 20)
        lines = ["💤 مشتریان بدون تراکنش امتیاز در ۳۰ روز اخیر"]
        lines.extend(f"• {r['first_name'] or 'بدون نام'} | {r['user_id']} | {r['balance']} امتیاز" for r in rows)
        lines.append("این معیار، آخرین خرید واقعی را نشان نمی‌دهد؛ فقط نبود تراکنش امتیاز را می‌سنجد.")
        await ctx.reply("\n".join(lines)[:3900])

    @bot.on_command("/exportcsv")
    async def export_csv(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        parts = (ctx.text or "").split()
        offset = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        rows = await db.export_members(ctx.env, 100)
        if not rows:
            await ctx.reply("هنوز عضوی ثبت نشده است.")
            return
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["telegram_user_id", "first_name", "username", "joined_at", "points_balance"])
        for row in rows[offset:offset + 35]:
            writer.writerow([row["user_id"], row["first_name"], row["username"], row["joined_at"], row["points_balance"]])
        await ctx.reply(f"خروجی CSV؛ رکوردهای {offset + 1} تا {min(offset + 35, len(rows))} از حداکثر ۱۰۰ عضو:\n{buffer.getvalue()[:3500]}")
        if offset + 35 < min(len(rows), 100):
            await ctx.reply(f"برای بخش بعدی: /exportcsv {offset + 35}")

    @bot.on_command("/broadcast")
    async def broadcast(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        parts = (ctx.text or "").split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            await db.set_session(ctx.env, _uid(ctx), "broadcast_waiting", {})
            await ctx.reply("پیام متنی، عکس، ویدئو یا فایل را در پیام بعدی بفرست تا پیش‌نمایش ساخته شود. برای لغو /cancelbroadcast را بزن.")
            return
        await db.set_session(ctx.env, _uid(ctx), "broadcast_draft", {"text": parts[1][:3500]})
        await ctx.reply("📣 پیش‌نمایش پیام:\n\n" + parts[1][:2800] + "\n\nبرای ارسال، /confirmbroadcast را بفرست. برای لغو، /cancelbroadcast.")

    @bot.on_command("/confirmbroadcast")
    async def confirm_broadcast(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        session = await db.get_session(ctx.env, _uid(ctx))
        if not session or session.get("state") != "broadcast_draft":
            await ctx.reply("پیش‌نویس فعالی وجود ندارد. ابتدا /broadcast متن را بفرست.")
            return
        parts = (ctx.text or "").split()
        offset = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        recipients = await db.list_members(ctx.env, 40, offset)
        total = await db.get_member_count(ctx.env)
        if not recipients:
            await ctx.reply("گیرنده دیگری باقی نمانده است.")
            await db.clear_session(ctx.env, _uid(ctx))
            return
        await ctx.reply(f"ارسال بخش {offset // 40 + 1}؛ {len(recipients)} گیرنده از {total}.")
        sent = failed = 0
        for recipient in recipients:
            try:
                payload = session.get("payload") or {}
                if "message_id" in payload:
                    await telegram_copy_message(
                        ctx.env.BOT_TOKEN, recipient["user_id"],
                        payload["chat_id"], payload["message_id"]
                    )
                else:
                    await telegram_send_text(ctx.env.BOT_TOKEN, recipient["user_id"], payload["text"])
                sent += 1
            except Exception:
                failed += 1
            await asyncio.sleep(0.04)
        next_offset = offset + len(recipients)
        if next_offset < total:
            await ctx.reply(f"بخش تمام شد. موفق: {sent} | ناموفق: {failed}\nبرای ادامه: /confirmbroadcast {next_offset}\nبرای لغو: /cancelbroadcast")
        else:
            await ctx.reply(f"ارسال تمام شد. موفق: {sent} | ناموفق: {failed}")
            await db.clear_session(ctx.env, _uid(ctx))

    @bot.on_command("/cancelbroadcast")
    async def cancel_broadcast(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        await db.clear_session(ctx.env, _uid(ctx))
        await ctx.reply("ارسال همگانی لغو شد و پیش‌نویس پاک شد.")

    @bot.on_message
    async def capture_broadcast_message(ctx: Context):
        if not _admin(ctx) or str(ctx.text or "").startswith("/"):
            return
        session = await db.get_session(ctx.env, _uid(ctx))
        if not session or session.get("state") != "broadcast_waiting":
            return
        chat_id = getattr(ctx, "chat_id", None)
        message_id = getattr(ctx, "message_id", None)
        if chat_id is None or message_id is None:
            await ctx.reply("پیام قابل ذخیره نیست؛ دوباره /broadcast را اجرا کن.")
            return
        await db.set_session(
            ctx.env, _uid(ctx), "broadcast_draft",
            {"chat_id": int(chat_id), "message_id": int(message_id)}
        )
        total = await db.get_member_count(ctx.env)
        preview = (ctx.text or "").strip()
        if not preview:
            preview = "پیام رسانه‌ای (عکس، ویدئو یا فایل)"
        await ctx.reply(
            f"📣 پیش‌نمایش آماده شد:\n{preview[:1500]}\nگیرندگان: {total}\n"
            "برای ارسال حداکثر ۴۰ نفر، /confirmbroadcast را بفرست. "
            "برای ادامه batch بعدی، offset اعلام‌شده را وارد کن. برای لغو /cancelbroadcast."
        )

    @bot.on_command("/pending")
    async def pending(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        rows = await db.get_redemptions(ctx.env, "pending", 30)
        if not rows:
            await ctx.reply("درخواست در انتظار بررسی وجود ندارد.")
            return
        lines = ["درخواست‌های در انتظار:"]
        lines.extend(f"#{r['id']} | مشتری {r['user_id']} | {r['reward_name']} | {r['points']} امتیاز" for r in rows)
        await ctx.reply("\n".join(lines)[:3900])

    async def decide(ctx, approve):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        parts = (ctx.text or "").split()
        if len(parts) != 2 or not parts[1].isdigit():
            await ctx.reply("شناسه درخواست را وارد کنید؛ مثال: /approve 12")
            return
        result = await db.decide_redemption(ctx.env, int(parts[1]), _uid(ctx), approve)
        if not result["changed"]:
            await ctx.reply("درخواست پیدا نشد یا قبلاً بررسی شده است.")
            return
        status = "تأیید شد" if result["row"]["status"] == "approved" else "رد شد"
        await ctx.reply(f"درخواست #{parts[1]} {status}.")
        if result["reason"] == "insufficient_points":
            await ctx.reply("امتیاز قابل استفاده مشتری کافی نبود؛ درخواست رد شد.")
        try:
            notification = (
                f"🎁 درخواست جایزه #{parts[1]} {status}.\\n"
                f"جایزه: {result['row']['reward_name']}\\n"
                + (f"امتیاز باقی‌مانده: {await db.get_balance(ctx.env, result['row']['user_id'])}"
                   if approve and result["reason"] == "ok" else "امتیازی کسر نشده است.")
            )
            await telegram_send_text(ctx.env.BOT_TOKEN, result["row"]["user_id"], notification)
        except Exception:
            pass

    @bot.on_command("/approve")
    async def approve(ctx: Context):
        await decide(ctx, True)

    @bot.on_command("/reject")
    async def reject(ctx: Context):
        await decide(ctx, False)

    @bot.on_command("/crm")
    async def crm(ctx: Context):
        if not _admin(ctx):
            await ctx.reply("دسترسی مدیر لازم است.")
            return
        row = await db.first(ctx.env, "SELECT COUNT(*) AS total FROM members")
        week = await db.first(ctx.env, "SELECT COUNT(*) AS n FROM members WHERE datetime(joined_at)>=datetime('now','-7 days')")
        pending_count = await db.first(ctx.env, "SELECT COUNT(*) AS n FROM redemptions WHERE status='pending'")
        await ctx.reply(
            f"👑 داشبورد CRM\nاعضا: {row['total']}\nعضو جدید ۷ روز: {week['n']}\nدرخواست جایزه معلق: {pending_count['n']}"
        )

    @bot.on_callback
    async def callbacks(ctx: Context):
        data = str(ctx.callback_data or "")
        uid = _uid(ctx)
        if data in ("lang:fa", "lang:en"):
            await ctx.answer_callback()
            language = data.split(":", 1)[1]
            await db.update_language(ctx.env, uid, language)
            await ctx.reply("زبان فارسی انتخاب شد." if language == "fa" else "English language selected.")
            return
        if data == "myid":
            await ctx.answer_callback()
            await ctx.reply(f"شناسه عددی شما: {uid}")
            return
        if data == "points":
            await ctx.answer_callback()
            await ctx.reply(f"⭐ امتیاز فعلی شما: {await db.get_balance(ctx.env, uid)}")
            return
        if data == "history":
            await ctx.answer_callback()
            rows = await db.get_transactions(ctx.env, uid, 10)
            await ctx.reply("📜 سابقه امتیاز:\n" + ("\n".join(f"{r['points']:+d} — {r['note']}" for r in rows) if rows else "سابقه‌ای وجود ندارد."))
            return
        if data == "rewards":
            await ctx.answer_callback()
            await rewards(ctx)
            return
        if data == "invite":
            await ctx.answer_callback()
            await ctx.reply("📲 دعوت دوستان به باشگاه کافه King\nhttps://t.me/kpks10_bot")
            return
        if data == "menu:home":
            await ctx.answer_callback()
            await ctx.reply("👑 منوی اصلی کافه King:", reply_markup=main_menu(_admin(ctx)))
            return
        if data.startswith("menu:"):
            await ctx.answer_callback()
            category = data.split(":", 1)[1]
            section = CAFE_MENU.get(category)
            if not section:
                await ctx.reply("این بخش منو پیدا نشد.")
                return
            lines = [section["title"]]
            rows = []
            for index, item in enumerate(section["items"]):
                if category == "pizza":
                    lines.append(f"{item[0]} — یک‌نفره {item[1]} / دونفره {item[2]} هزار تومان")
                    rows.append([(f"{item[0]} یک‌نفره", f"pick:pizza:{index}:single"),
                                 (f"{item[0]} دونفره", f"pick:pizza:{index}:double")])
                else:
                    lines.append(f"{item[0]} — {item[1]} هزار تومان")
                    rows.append([(item[0], f"pick:{category}:{index}")])
            await ctx.reply("\n".join(lines), reply_markup=_keyboard(rows))
            return
        if data.startswith("pick:"):
            await ctx.answer_callback()
            parts = data.split(":")
            try:
                product = get_product(parts[1], int(parts[2]), parts[3] if len(parts) > 3 else "")
            except (ValueError, IndexError):
                await ctx.reply("محصول یا اندازه معتبر نیست.")
                return
            await db.cart_add(ctx.env, uid, product)
            await ctx.reply(f"✅ {product['name']} به سبد خرید اضافه شد. قیمت: {format_toman(product['price'])} تومان")
            return
        if data == "cart:show":
            await ctx.answer_callback()
            cart = await db.cart_get(ctx.env, uid)
            if not cart["items"]:
                await ctx.reply("سبد خرید خالی است.")
                return
            lines = ["🛒 سبد خرید"]
            rows = []
            for item in cart["items"]:
                lines.append(f"{item['product_name']} × {item['quantity']} — {format_toman(item['unit_price_toman']*item['quantity'])} تومان")
                rows.append([("−", f"cart:qty:{item['product_key']}:-1"),
                             ("+", f"cart:qty:{item['product_key']}:1"),
                             ("حذف", f"cart:remove:{item['product_key']}")])
            lines.append(f"جمع: {format_toman(cart['total_toman'])} تومان")
            rows.append([("ثبت سفارش", "cart:checkout")])
            await ctx.reply("\n".join(lines), reply_markup=_keyboard(rows))
            return
        if data.startswith("cart:qty:"):
            await ctx.answer_callback()
            parts = data.split(":")
            try:
                await db.cart_change(ctx.env, uid, parts[2], int(parts[3]))
                await ctx.reply("سبد به‌روزرسانی شد. برای مشاهده دوباره «سبد خرید» را بزن.")
            except (ValueError, IndexError):
                await ctx.reply("درخواست تغییر تعداد نامعتبر است.")
            return
        if data.startswith("cart:remove:"):
            await ctx.answer_callback()
            await db.cart_remove(ctx.env, uid, data.removeprefix("cart:remove:"))
            await ctx.reply("محصول از سبد حذف شد.")
            return
        if data == "cart:checkout":
            await ctx.answer_callback()
            try:
                order = await db.checkout(ctx.env, uid, _event(ctx, "checkout"))
                await ctx.reply(
                    f"🧾 سفارش {order['order_number']} ثبت شد.\n"
                    f"مبلغ: {format_toman(order['total_toman'])} تومان\n"
                    "وضعیت: در انتظار پرداخت؛ پرداخت تأیید نشده است.\n"
                    "برای هماهنگی نهایی با کافه تماس بگیرید."
                )
            except ValueError as exc:
                await ctx.reply(str(exc))
            return
        if data.startswith("redeem:"):
            await ctx.answer_callback()
            rid = data.split(":", 1)[1]
            reward = REWARDS.get(rid)
            if not reward:
                await ctx.reply("این جایزه پیدا نشد.")
                return
            try:
                row = await db.create_redemption(
                    ctx.env, uid, rid, reward["name"], reward["points"], _event(ctx, f"redeem:{rid}")
                )
                await ctx.reply(f"🎁 درخواست جایزه #{row['id']} ثبت شد. تا تأیید مدیر امتیازی کسر نمی‌شود.")
                try:
                    await telegram_send_text(
                        ctx.env.BOT_TOKEN, int(ctx.env.ADMIN_ID),
                        f"🔔 درخواست جایزه جدید\\nدرخواست: {row['id']}\\nمشتری: {uid}\\nجایزه: {reward['name']}\\nامتیاز: {reward['points']}\\n/approve {row['id']} یا /reject {row['id']}"
                    )
                except Exception:
                    pass
            except ValueError as exc:
                await ctx.reply(str(exc))
            return
        if data == "admin:pending":
            await ctx.answer_callback()
            await pending(ctx)
            return
        if data == "crm:stats":
            await ctx.answer_callback()
            await crm(ctx)
            return
        await ctx.answer_callback("عملیات ناشناخته است.")

    return bot
