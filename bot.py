from cart_core import (
    CAFE_MENU as CART_MENU, init_cart_db, add_item, get_cart,
    change_quantity, remove_item, clear_cart, checkout, format_toman,
)
from pathlib import Path
from i18n import t, SUPPORTED_LANGS, LANGUAGE_NAMES
import socket

_original_getaddrinfo = socket.getaddrinfo

def _ipv4_first_getaddrinfo(*args, **kwargs):
    results = _original_getaddrinfo(*args, **kwargs)
    ipv4 = [r for r in results if r[0] == socket.AF_INET]
    return ipv4 + [r for r in results if r[0] != socket.AF_INET]

socket.getaddrinfo = _ipv4_first_getaddrinfo

import os
import re
import sqlite3
import asyncio
import csv
import io
from telegram.error import TelegramError
from telegram.ext import MessageHandler, filters
import logging
from datetime import datetime, timezone

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes
)

BOT_TOKEN = (os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN") or "").strip()
ADMIN_ID_RAW = os.getenv("ADMIN_ID", "").strip()
ADMIN_ID = int(ADMIN_ID_RAW) if ADMIN_ID_RAW.isdigit() else None
DB_PATH = os.getenv("DB_PATH", "data/loyalty.db")

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("cafe-club")

REWARDS = {
    "1": {"name": "سس ویژه رایگان", "points": 100},
    "2": {"name": "سیب‌زمینی کوچک", "points": 500},
    "3": {"name": "نوشیدنی منتخب", "points": 800},
}

def db():
    Path(DB_PATH).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS members (
                user_id INTEGER PRIMARY KEY,
                first_name TEXT NOT NULL DEFAULT '',
                username TEXT NOT NULL DEFAULT '',
                joined_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                points INTEGER NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                admin_id INTEGER NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS redemptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                reward_id TEXT NOT NULL,
                reward_name TEXT NOT NULL,
                points INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                language TEXT NOT NULL DEFAULT 'fa',
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customer_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                admin_id INTEGER NOT NULL,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def get_balance(user_id):
    with db() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(points), 0) AS balance FROM transactions WHERE user_id=?",
            (user_id,),
        ).fetchone()
        return int(row["balance"])

def is_admin(user_id):
    return ADMIN_ID is not None and user_id == ADMIN_ID

def get_language(user_id):
    with db() as conn:
        row = conn.execute("SELECT language FROM user_settings WHERE user_id=?", (user_id,)).fetchone()
    return row["language"] if row and row["language"] in SUPPORTED_LANGS else os.getenv("DEFAULT_LANG", "fa")

def set_language(user_id, language):
    if language not in SUPPORTED_LANGS:
        raise ValueError("Unsupported language")
    with db() as conn:
        conn.execute("""
            INSERT INTO user_settings(user_id, language, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET language=excluded.language, updated_at=excluded.updated_at
        """, (user_id, language, now()))

async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_language(update.effective_user.id)
    keyboard = [[InlineKeyboardButton(LANGUAGE_NAMES[code], callback_data=f"lang:{code}")]
                for code in SUPPORTED_LANGS]
    await update.effective_message.reply_text(
        t("choose_language", lang), reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    code = query.data.split(":", 1)[1]
    if code not in SUPPORTED_LANGS:
        await query.answer("Invalid language", show_alert=True)
        return
    set_language(query.from_user.id, code)
    await query.answer()
    await query.message.reply_text(t("language_changed", code))

async def language_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await language_command(update, context)



async def crm_home(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_admin(user.id):
        if update.callback_query:
            await update.callback_query.answer("دسترسی مدیر لازم است.", show_alert=True)
        return

    context.user_data.pop("crm_state", None)
    context.user_data.pop("crm_target_id", None)
    keyboard = [
        [InlineKeyboardButton("📊 داشبورد مدیریتی", callback_data="crm:stats")],
        [InlineKeyboardButton("🔎 جست‌وجوی مشتری", callback_data="crm:search")],
        [InlineKeyboardButton("⭐ مشتریان برتر", callback_data="crm:top")],
        [InlineKeyboardButton("💤 مشتریان غیرفعال", callback_data="crm:inactive")],
        [InlineKeyboardButton("📥 خروجی اعضا (CSV)", callback_data="crm:export")],
        [InlineKeyboardButton("🏠 منوی اصلی", callback_data="menu:home")],
    ]
    text = "👑 پنل حرفه‌ای CRM\n\nمدیریت مشتریان، وفاداری و گزارش‌گیری\nیک بخش را انتخاب کن."
    if update.callback_query:
        await update.callback_query.message.reply_text(
            text, reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await update.effective_message.reply_text(
            text, reply_markup=InlineKeyboardMarkup(keyboard)
        )


async def crm_show_profile(message, user_id: int):
    with db() as conn:
        member = conn.execute(
            "SELECT * FROM members WHERE user_id=?", (user_id,)
        ).fetchone()
        if not member:
            await message.reply_text("❌ مشتری با این شناسه پیدا نشد.")
            return

        balance = conn.execute(
            "SELECT COALESCE(SUM(points),0) FROM transactions WHERE user_id=?",
            (user_id,)
        ).fetchone()[0]
        transactions = conn.execute(
            "SELECT points,note,created_at FROM transactions "
            "WHERE user_id=? ORDER BY id DESC LIMIT 8", (user_id,)
        ).fetchall()
        rewards = conn.execute(
            "SELECT reward_name,points,status,created_at FROM redemptions "
            "WHERE user_id=? ORDER BY id DESC LIMIT 5", (user_id,)
        ).fetchall()
        notes = conn.execute(
            "SELECT note,created_at FROM customer_notes "
            "WHERE user_id=? ORDER BY id DESC LIMIT 5", (user_id,)
        ).fetchall()

    username = ("@" + member["username"]) if member["username"] else "ندارد"
    lines = [
        "👤 پروفایل مشتری",
        f"شناسه: {user_id}",
        f"نام: {member['first_name'] or 'ثبت نشده'}",
        f"نام کاربری: {username}",
        f"عضویت: {member['joined_at']}",
        f"⭐ موجودی امتیاز: {balance}",
        "",
        "📜 آخرین تراکنش‌های امتیاز:",
    ]
    lines += [
        f"• {r['points']:+} | {r['note'] or 'بدون توضیح'} | {r['created_at']}"
        for r in transactions
    ] or ["• سابقه‌ای وجود ندارد."]
    lines += ["", "🎁 آخرین پاداش‌ها:"]
    lines += [
        f"• {r['reward_name']} | {r['points']} امتیاز | {r['status']} | {r['created_at']}"
        for r in rewards
    ] or ["• سابقه‌ای وجود ندارد."]
    lines += ["", "📝 یادداشت‌های مدیریتی:"]
    lines += [
        f"• {r['created_at']}: {r['note']}" for r in notes
    ] or ["• یادداشتی ثبت نشده است."]

    keyboard = [
        [InlineKeyboardButton("📝 افزودن یادداشت", callback_data=f"crm:note:{user_id}")],
        [InlineKeyboardButton("🔄 بازگشت به CRM", callback_data="crm:home")],
    ]
    await message.reply_text(
        "\n".join(lines)[:3900],
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def crm_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not is_admin(query.from_user.id):
        await query.answer("دسترسی مدیر لازم است.", show_alert=True)
        return
    await query.answer()
    data = query.data

    if data == "crm:home":
        await crm_home(update, context)
        return

    if data == "crm:search":
        context.user_data.pop("broadcast_waiting", None)
        context.user_data.pop("broadcast_message_id", None)
        context.user_data["crm_state"] = "search"
        await query.message.reply_text(
            "🔎 شناسه عددی تلگرام مشتری را بفرست.\nبرای لغو، /cancel را ارسال کن."
        )
        return

    if data == "crm:stats":
        with db() as conn:
            total = conn.execute("SELECT COUNT(*) FROM members").fetchone()[0]
            week = conn.execute("SELECT COUNT(*) FROM members WHERE datetime(joined_at)>=datetime('now','-7 days')").fetchone()[0]
            month = conn.execute("SELECT COUNT(*) FROM members WHERE datetime(joined_at)>=datetime('now','-30 days')").fetchone()[0]
            points_out = conn.execute("SELECT COALESCE(SUM(CASE WHEN points>0 THEN points ELSE 0 END),0) FROM transactions").fetchone()[0]
            points_used = conn.execute("SELECT COALESCE(SUM(points),0) FROM redemptions WHERE lower(status) IN ('approved','approved_paid','completed','تأییدشده','تاییدشده')").fetchone()[0]
            pending = conn.execute("SELECT COUNT(*) FROM redemptions WHERE status='pending'").fetchone()[0]
        text = (f"📊 داشبورد مدیریتی\n\n👥 کل اعضا: {total}\n🆕 عضو جدید در ۷ روز: {week}\n📅 عضو جدید در ۳۰ روز: {month}\n⭐ مجموع امتیازهای مثبت ثبت‌شده: {points_out}\n🎁 امتیاز پاداش‌های تأییدشده: {points_used}\n⏳ درخواست پاداش در انتظار: {pending}\n\nℹ️ آمار فروش فقط پس از اتصال به صندوق قابل محاسبه است.")
        await query.message.reply_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت به CRM", callback_data="crm:home")]]))
        return

    if data in ("crm:top", "crm:inactive"):
        with db() as conn:
            if data == "crm:top":
                rows = conn.execute("SELECT m.user_id,m.first_name,m.username,COALESCE(SUM(t.points),0) balance FROM members m LEFT JOIN transactions t ON t.user_id=m.user_id GROUP BY m.user_id ORDER BY balance DESC,m.joined_at ASC LIMIT 10").fetchall()
                title = "⭐ ۱۰ مشتری با بیشترین موجودی امتیاز"
            else:
                rows = conn.execute("SELECT m.user_id,m.first_name,m.username,COALESCE(SUM(t.points),0) balance FROM members m LEFT JOIN transactions t ON t.user_id=m.user_id WHERE NOT EXISTS (SELECT 1 FROM transactions tx WHERE tx.user_id=m.user_id AND datetime(tx.created_at)>=datetime('now','-30 days')) GROUP BY m.user_id ORDER BY m.joined_at ASC LIMIT 20").fetchall()
                title = "💤 مشتریان بدون تراکنش امتیاز در ۳۰ روز اخیر\n(این معیار جایگزین قطعیِ آخرین خرید نیست.)"
        lines = [title, ""]
        lines += [f"• {r['first_name'] or 'بدون نام'} | @{r['username'] or 'ندارد'} | شناسه: {r['user_id']} | امتیاز: {r['balance']}" for r in rows]
        if not rows:
            lines.append("موردی پیدا نشد.")
        await query.message.reply_text("\n".join(lines)[:3900], reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 بازگشت", callback_data="crm:home")]]))
        return

    if data == "crm:export":
        with db() as conn:
            rows = conn.execute("SELECT m.user_id,m.first_name,m.username,m.joined_at,COALESCE(SUM(t.points),0) AS balance FROM members m LEFT JOIN transactions t ON t.user_id=m.user_id GROUP BY m.user_id ORDER BY m.joined_at DESC").fetchall()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["telegram_user_id", "first_name", "username", "joined_at", "points_balance"])
        writer.writerows([[r["user_id"], r["first_name"], r["username"], r["joined_at"], r["balance"]] for r in rows])
        file_obj = io.BytesIO(("\ufeff" + output.getvalue()).encode("utf-8"))
        file_obj.name = "cafe_members.csv"
        file_obj.seek(0)
        await query.message.reply_document(document=file_obj, caption=f"📥 خروجی اعضای باشگاه\nتعداد اعضا: {len(rows)}\nفقط برای استفاده مدیریتی؛ اطلاعات مشتریان را محرمانه نگه دار.")
        return

    match = re.fullmatch(r"crm:(note|profile):(\d+)", data)
    if match:
        action, raw_id = match.groups()
        target_id = int(raw_id)
        if action == "profile":
            await crm_show_profile(query.message, target_id)
        else:
            context.user_data.pop("broadcast_waiting", None)
            context.user_data.pop("broadcast_message_id", None)
            context.user_data["crm_state"] = "note"
            context.user_data["crm_target_id"] = target_id
            await query.message.reply_text(
                f"یادداشت مشتری {target_id} را ارسال کن.\nبرای لغو، /cancel را بفرست."
            )


async def crm_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg = update.effective_message
    if not user or not is_admin(user.id) or not msg or not msg.text:
        return
    state = context.user_data.get("crm_state")
    if state not in ("search", "note"):
        return

    if state == "search":
        raw = msg.text.strip()
        if not raw.isdigit():
            await msg.reply_text("شناسه باید عددی باشد. دوباره بفرست یا /cancel را بزن.")
            return
        context.user_data.pop("crm_state", None)
        await crm_show_profile(msg, int(raw))
        return

    note = msg.text.strip()
    target_id = context.user_data.get("crm_target_id")
    if not target_id or not note:
        await msg.reply_text("شناسه مشتری یا متن یادداشت معتبر نیست.")
        return
    with db() as conn:
        exists = conn.execute(
            "SELECT 1 FROM members WHERE user_id=?", (target_id,)
        ).fetchone()
        if not exists:
            await msg.reply_text("مشتری پیدا نشد؛ یادداشت ثبت نشد.")
            context.user_data.pop("crm_state", None)
            context.user_data.pop("crm_target_id", None)
            return
        conn.execute(
            "INSERT INTO customer_notes(user_id,admin_id,note,created_at) VALUES(?,?,?,?)",
            (target_id, user.id, note[:2000], now())
        )
    context.user_data.pop("crm_state", None)
    context.user_data.pop("crm_target_id", None)
    await msg.reply_text("✅ یادداشت مدیریتی ثبت شد.")
    await crm_show_profile(msg, target_id)


async def crm_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    context.user_data.pop("crm_state", None)
    context.user_data.pop("crm_target_id", None)
    await update.effective_message.reply_text("عملیات CRM لغو شد.")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    with db() as conn:
        conn.execute("""
            INSERT INTO members(user_id, first_name, username, joined_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                first_name=excluded.first_name,
                username=excluded.username
        """, (user.id, user.first_name or "", user.username or "", now()))
    lang = get_language(user.id)
    keyboard = [
        [InlineKeyboardButton(t("menu_language", lang), callback_data="lang:menu")],
        [InlineKeyboardButton(t("menu_food", lang), callback_data="menu:food"),
         InlineKeyboardButton(t("menu_pizza", lang), callback_data="menu:pizza")],
        [InlineKeyboardButton(t("menu_hot", lang), callback_data="menu:hot"),
         InlineKeyboardButton(t("menu_cold", lang), callback_data="menu:cold")],
        [InlineKeyboardButton(t("menu_points", lang), callback_data="points"),
         InlineKeyboardButton(t("menu_rewards", lang), callback_data="rewards")],
        [InlineKeyboardButton(t("menu_history", lang), callback_data="history"),
         InlineKeyboardButton(t("menu_myid", lang), callback_data="myid")],
        [InlineKeyboardButton(t("menu_invite", lang), callback_data="invite")],
        [InlineKeyboardButton(t("menu_cart", lang), callback_data="cart:show")],
    ]
    if is_admin(user.id):
        keyboard.append([
            InlineKeyboardButton("📣 ارسال همگانی", callback_data="broadcast:start")
        ])
        keyboard.append([
            InlineKeyboardButton("👥 مدیریت مشتریان", callback_data="crm:home")
        ])
    await update.message.reply_text(
        t("welcome", lang, name=user.first_name or "دوست"),
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        t("myid_text", get_language(update.effective_user.id), user_id=update.effective_user.id)
    )

async def points(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.effective_message.reply_text(t("points_balance", get_language(uid), points=get_balance(uid)))

async def rewards(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    balance = get_balance(uid)
    lang = get_language(uid)
    rows = [t("rewards_list", lang), t("points_balance", lang, points=balance), ""]
    keyboard = []
    for rid, reward in REWARDS.items():
        rows.append(f"{rid}. {reward['name']} — {reward['points']} امتیاز")
        keyboard.append([InlineKeyboardButton(
            t("request_reward", lang, reward=reward["name"]), callback_data=f"redeem:{rid}"
        )])
    rows += ["", "درخواست جایزه برای مدیر ارسال می‌شود؛ تحویل جایزه پس از تأیید مدیر است."]
    await update.effective_message.reply_text(
        "\n".join(rows), reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    with db() as conn:
        rows = conn.execute(
            "SELECT points, note, created_at FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT 10",
            (uid,),
        ).fetchall()
    if not rows:
        await update.effective_message.reply_text(t("history_empty", get_language(uid)))
        return
    lines = [t("history_title", get_language(uid))]
    for row in rows:
        sign = "+" if row["points"] > 0 else ""
        lines.append(f"{sign}{row['points']} امتیاز — {row['note'] or 'بدون توضیح'}")
    await update.effective_message.reply_text("\n".join(lines))

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = t("help_customer", get_language(update.effective_user.id))
    if is_admin(update.effective_user.id):
        text += (
            "\n\nفرمان‌های مدیر:\n"
            "/addpoints USER_ID POINTS توضیح\n"
            "/members\n"
            "/pending\n"
            "/approve REDEMPTION_ID\n"
            "/reject REDEMPTION_ID"
        )
    await update.effective_message.reply_text(text)

async def addpoints(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("این فرمان فقط برای مدیر باشگاه فعال است.")
        return
    if len(context.args) < 2:
        await update.effective_message.reply_text("روش استفاده:\n/addpoints USER_ID POINTS توضیح\nمثال:\n/addpoints 123456789 50 خرید شماره 102")
        return
    try:
        target = int(context.args[0])
        amount = int(context.args[1])
        note = " ".join(context.args[2:]) or "ثبت امتیاز توسط مدیر"
        if amount == 0:
            raise ValueError()
    except ValueError:
        await update.effective_message.reply_text("شناسه و امتیاز باید عدد باشند و امتیاز نباید صفر باشد.")
        return
    with db() as conn:
        exists = conn.execute("SELECT user_id FROM members WHERE user_id=?", (target,)).fetchone()
        if not exists:
            await update.effective_message.reply_text("این مشتری هنوز ربات را باز نکرده و عضو نشده است. از او بخواه ابتدا /start را بزند.")
            return
        conn.execute(
            "INSERT INTO transactions(user_id, points, note, created_at, admin_id) VALUES (?, ?, ?, ?, ?)",
            (target, amount, note, now(), update.effective_user.id),
        )
    await update.effective_message.reply_text(f"ثبت شد: {amount:+d} امتیاز برای شناسه {target}.")
    try:
        await context.bot.send_message(
            chat_id=target,
            text=f"🎉 امتیاز باشگاهت به‌روزرسانی شد.\nتغییر امتیاز: {amount:+d}\nتوضیح: {note}\nموجودی فعلی: {get_balance(target)}"
        )
    except Exception:
        log.info("Could not notify user %s", target)

async def members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text(
            "این فرمان فقط برای مدیر باشگاه فعال است."
        )
        return

    with db() as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM members"
        ).fetchone()[0]

        rows = conn.execute("""
            SELECT
                m.user_id,
                m.first_name,
                m.username,
                m.joined_at,
                COALESCE((
                    SELECT SUM(t.points)
                    FROM transactions t
                    WHERE t.user_id = m.user_id
                ), 0) AS balance,
                (
                    SELECT COUNT(*)
                    FROM transactions t
                    WHERE t.user_id = m.user_id
                ) AS transaction_count,
                (
                    SELECT COUNT(*)
                    FROM redemptions r
                    WHERE r.user_id = m.user_id AND r.status = 'pending'
                ) AS pending,
                (
                    SELECT COUNT(*)
                    FROM redemptions r
                    WHERE r.user_id = m.user_id AND r.status = 'approved'
                ) AS approved,
                (
                    SELECT COUNT(*)
                    FROM redemptions r
                    WHERE r.user_id = m.user_id AND r.status = 'rejected'
                ) AS rejected
            FROM members m
            ORDER BY m.joined_at DESC
        """).fetchall()

    messages = [f"👥 گزارش کامل باشگاه | تعداد اعضا: {total}"]

    for i, row in enumerate(rows, 1):
        username = "@" + row["username"] if row["username"] else "ندارد"
        messages.append(
            f"\n👤 عضو {i}: {row['first_name'] or 'بدون نام'}\n"
            f"🆔 شناسه تلگرام: {row['user_id']}\n"
            f"🔹 نام کاربری: {username}\n"
            f"📅 تاریخ عضویت: {row['joined_at'] or 'نامشخص'}\n"
            f"⭐ امتیاز فعلی: {row['balance']}\n"
            f"📜 تعداد تراکنش‌ها: {row['transaction_count']}\n"
            f"🎁 درخواست جایزه: در انتظار {row['pending']} | "
            f"تأییدشده {row['approved']} | ردشده {row['rejected']}\n"
            "────────────"
        )

    if not rows:
        messages.append("هنوز عضوی ثبت نشده است.")

    chunk = ""
    for item in messages:
        if len(chunk) + len(item) + 1 > 3500 and chunk:
            await update.effective_message.reply_text(chunk)
            chunk = ""
        chunk += item + "\n"

    if chunk.strip():
        await update.effective_message.reply_text(chunk.strip())


async def invite_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    bot_link = "https://t.me/kpks10_bot"
    qr_path = Path(__file__).resolve().parent / "king_cafe_qr.png"
    message = (
        t("invite_text", get_language(query.from_user.id), bot_link=bot_link)
    )
    if qr_path.is_file():
        with qr_path.open("rb") as qr_file:
            await query.message.reply_photo(photo=qr_file, caption=message)
    else:
        await query.message.reply_text(message)


async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    lang = get_language(query.from_user.id)

    if data == "menu:home":
        keyboard = [
            [InlineKeyboardButton(t("menu_food", lang), callback_data="menu:food"),
             InlineKeyboardButton(t("menu_pizza", lang), callback_data="menu:pizza")],
            [InlineKeyboardButton(t("menu_hot", lang), callback_data="menu:hot"),
             InlineKeyboardButton(t("menu_cold", lang), callback_data="menu:cold")],
            [InlineKeyboardButton(t("menu_points", lang), callback_data="points"),
             InlineKeyboardButton(t("menu_rewards", lang), callback_data="rewards")],
            [InlineKeyboardButton(t("menu_history", lang), callback_data="history"),
             InlineKeyboardButton(t("menu_myid", lang), callback_data="myid")],
        ]
        if is_admin(query.from_user.id):
            keyboard.append([
                InlineKeyboardButton("📣 ارسال همگانی", callback_data="broadcast:start")
            ])
            keyboard.append([
                InlineKeyboardButton("👥 مدیریت مشتریان", callback_data="crm:home")
            ])
        await query.message.reply_text(
            f"👑 {CAFE_NAME}\n\n{t('menu_choose', lang)}",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return

    category = data.removeprefix("menu:")
    section = CAFE_MENU.get(category)
    if not section:
        await query.message.reply_text("این بخش منو پیدا نشد.")
        return

    lines = [t("menu_" + category, lang), "━━━━━━━━━━━━━━"]
    keyboard = []

    for index, item in enumerate(section["items"]):
        if category == "pizza":
            name, single_price, double_price = item
            lines.append(f"🍕 {name}\nیک‌نفره: {single_price} | دونفره: {double_price}")
            keyboard.append([
                InlineKeyboardButton(
                    f"{name} یک‌نفره {single_price}",
                    callback_data=f"menu:pick:pizza:{index}:single"
                ),
                InlineKeyboardButton(
                    f"دونفره {double_price}",
                    callback_data=f"menu:pick:pizza:{index}:double"
                ),
            ])
        else:
            name, price = item
            lines.append(f"▪️ {name} — {price}")
            keyboard.append([
                InlineKeyboardButton(
                    f"{name} · {price}",
                    callback_data=f"menu:pick:{category}:{index}"
                )
            ])

    keyboard.append([
        InlineKeyboardButton("🔙 منوی اصلی", callback_data="menu:home")
    ])
    await query.message.reply_text(
        "\n".join(lines),
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def menu_pick_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    lang = get_language(query.from_user.id)
    await query.answer()
    parts = query.data.split(":")

    try:
        category = parts[2]
        index = int(parts[3])
        item = CAFE_MENU[category]["items"][index]
    except (IndexError, KeyError, ValueError):
        await query.message.reply_text("محصول پیدا نشد؛ دوباره از منو انتخاب کن.")
        return

    size = ""
    if category == "pizza":
        size = parts[4] if len(parts) > 4 else ""
        if size == "single":
            name, price, size_text = item[0], item[1], "یک‌نفره"
        elif size == "double":
            name, price, size_text = item[0], item[2], "دونفره"
        else:
            await query.message.reply_text("اندازه پیتزا مشخص نیست.")
            return
    else:
        name, price = item
        size_text = ""

    add_callback = f"cart:add:{category}:{index}"
    if category == "pizza":
        add_callback += f":{size}"

    title = f"{name} ({size_text})" if size_text else name
    await query.message.reply_text(
        f"🍽 انتخاب شما: {title}\nقیمت: {price} هزار تومان",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ افزودن به سبد خرید", callback_data=add_callback)],
            [InlineKeyboardButton(t("view_cart_button", lang), callback_data="cart:show")],
            [InlineKeyboardButton("🔙 بازگشت به دسته", callback_data=f"menu:{category}")],
            [InlineKeyboardButton("🏠 منوی اصلی", callback_data="menu:home")],
        ]),
    )


async def cart_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    uid = query.from_user.id
    lang = get_language(uid)
    await query.answer()

    try:
        if data == "cart:show":
            cart = get_cart(DB_PATH, uid)
            lines = [t("cart_title", lang)]
            keyboard = []
            for item in cart["items"]:
                name = item["product_name"]
                if item["size"]:
                    name += f" ({item['size']})"
                lines.append(
                    f"{name}: {t('quantity_label', lang, quantity=item['quantity'])} — "
                    f"{format_toman(item['unit_price_toman'] * item['quantity'])}"
                )
                key = item["product_key"]
                keyboard.append([
                    InlineKeyboardButton("➖", callback_data=f"cart:qty:{key}:-1"),
                    InlineKeyboardButton(t("quantity_label", lang, quantity=item['quantity']), callback_data="cart:show"),
                    InlineKeyboardButton("➕", callback_data=f"cart:qty:{key}:1"),
                    InlineKeyboardButton("🗑", callback_data=f"cart:remove:{key}"),
                ])
            lines.append("\n" + t("cart_total", lang, amount=format_toman(cart['total_toman'])))
            if cart["items"]:
                keyboard.append([InlineKeyboardButton(t("checkout_button", lang), callback_data="cart:checkout")])
                keyboard.append([InlineKeyboardButton(t("clear_cart_button", lang), callback_data="cart:clear")])
            else:
                lines.append(t("cart_empty", lang))
            keyboard.append([InlineKeyboardButton(t("menu_button", lang), callback_data="menu:home")])
            await query.message.reply_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(keyboard))
            return

        if data.startswith("cart:add:"):
            parts = data.split(":")
            if len(parts) not in (4, 5):
                raise ValueError(t("invalid_cart_request", lang))
            category, index = parts[2], int(parts[3])
            size = parts[4] if len(parts) == 5 else ""
            product = add_item(DB_PATH, uid, category, index, size)
            await query.message.reply_text(
                t("cart_added", lang, product=product['name'] + (f" ({product['size']})" if product["size"] else "")),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(t("view_cart_button", lang), callback_data="cart:show")],
                    [InlineKeyboardButton(t("continue_shopping", lang), callback_data=f"menu:{category}")],
                ]),
            )
            return

        if data.startswith("cart:qty:"):
            parts = data.split(":")
            if len(parts) != 4 or parts[3] not in ("-1", "1"):
                raise ValueError(t("invalid_cart_request", lang))
            change_quantity(DB_PATH, uid, parts[2], int(parts[3]))
            await query.message.reply_text(
                t("cart_updated", lang),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(t("view_cart_button", lang), callback_data="cart:show")]
                ]),
            )
            return

        if data.startswith("cart:remove:"):
            key = data.removeprefix("cart:remove:")
            if not key or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789_" for c in key):
                raise ValueError(t("invalid_cart_request", lang))
            remove_item(DB_PATH, uid, key)
            await query.message.reply_text(
                t("item_removed", lang),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(t("view_cart_button", lang), callback_data="cart:show")]
                ]),
            )
            return

        if data == "cart:clear":
            clear_cart(DB_PATH, uid)
            await query.message.reply_text(
                t("cart_cleared", lang),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(t("back_to_menu", lang), callback_data="menu:home")]
                ]),
            )
            return

        if data == "cart:checkout":
            result = checkout(DB_PATH, uid)

            # اطلاع‌رسانی مدیر؛ خطای ارسال نباید ثبت سفارش را باطل کند.
            if ADMIN_ID is not None:
                admin_text = (
                    "🛎 سفارش جدید کافه King\n\n"
                    f"شماره سفارش: {result['order_number']}\n"
                    f"شناسه تلگرام مشتری: {uid}\n"
                    f"مبلغ: {format_toman(result['total_toman'])}\n"
                    "وضعیت سفارش: در انتظار پرداخت\n"
                    "وضعیت پرداخت: تأییدنشده"
                )
                try:
                    await context.bot.send_message(
                        chat_id=ADMIN_ID,
                        text=admin_text,
                    )
                except Exception:
                    log.exception(
                        "Order saved but admin notification failed; "
                        "order=%s user_id=%s",
                        result["order_number"], uid
                    )
            else:
                log.warning(
                    "Order saved but ADMIN_ID is not configured; "
                    "order=%s user_id=%s",
                    result["order_number"], uid
                )
            await query.message.reply_text(
                t("order_saved", lang) + "\n\n"
                + t("order_number", lang, number=result["order_number"]) + "\n"
                + t("amount", lang, amount=format_toman(result["total_toman"])) + "\n"
                + t("order_pending", lang) + "\n"
                + t("payment_unconfirmed", lang) + "\n\n"
                + t("contact_cafe", lang) + "\n"
                + "📞 09105750633 — Sohrabi\n\n"
                + t("payment_disclaimer", lang),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(t("back_to_menu", lang), callback_data="menu:home")]
                ]),
            )
            return

    except ValueError as exc:
        await query.message.reply_text(f"⚠️ {exc}")
    except Exception:
        log.exception("Cart action failed; user_id=%s", uid)
        await query.message.reply_text(
            t("cart_error", lang)
        )

async def order_call_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(
        "🛒 ثبت سفارش کافه King\n\n"
        "برای سفارش محصول انتخاب‌شده با کافه تماس بگیرید:\n"
        "📞 09105750633 — سهرابی\n\n"
        "هنگام تماس، نام محصول و اندازه انتخابی را اعلام کنید.\n"
        "سفارش هنوز به‌صورت خودکار ثبت نشده است."
    )


async def redeem_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    lang = get_language(uid)
    data = query.data
    if data == "points":
        await query.message.reply_text(t("points_balance", lang, points=get_balance(uid)))
        return
    if data == "rewards":
        lines = [t("rewards_list", lang)]
        for rid, reward in REWARDS.items():
            lines.append(f"{rid}. {reward['name']} — {reward['points']}")
        await query.message.reply_text("\n".join(lines))
        return
    if data == "history":
        with db() as conn:
            rows = conn.execute("SELECT points, note FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT 10", (uid,)).fetchall()
        if not rows:
            await query.message.reply_text(t("history_empty", lang))
        else:
            await query.message.reply_text(t("history_title", lang) + "\n" + "\n".join(f"{r['points']:+d} — {r['note']}" for r in rows))
        return
    if data == "myid":
        await query.message.reply_text(t("myid_text", lang, user_id=uid))
        return
    if data.startswith("redeem:"):
        rid = data.split(":", 1)[1]
        reward = REWARDS.get(rid)
        if not reward:
            await query.message.reply_text("این جایزه پیدا نشد.")
            return
        with db() as conn:
            conn.execute("BEGIN IMMEDIATE")
            balance_row = conn.execute(
                "SELECT COALESCE(SUM(points), 0) AS balance "
                "FROM transactions WHERE user_id=?",
                (uid,),
            ).fetchone()
            balance = int(balance_row["balance"])

            reserved_row = conn.execute(
                "SELECT COALESCE(SUM(points), 0) AS reserved "
                "FROM redemptions WHERE user_id=? AND status='pending'",
                (uid,),
            ).fetchone()
            reserved = int(reserved_row["reserved"])
            available = balance - reserved

            if available < reward["points"]:
                await query.message.reply_text(
                    f"برای این جایزه {reward['points']} امتیاز لازم است. "
                    f"موجودی کل: {balance}؛ امتیاز رزروشده: {reserved}؛ "
                    f"قابل استفاده: {max(0, available)}."
                )
                return

            cur = conn.execute(
                "INSERT INTO redemptions(user_id, reward_id, reward_name, points, status, created_at) VALUES (?, ?, ?, ?, 'pending', ?)",
                (uid, rid, reward["name"], reward["points"], now()),
            )
            redemption_id = cur.lastrowid
        await query.message.reply_text(
            f"درخواست جایزه ثبت شد 🎁\nشماره درخواست: {redemption_id}\n"
            "پس از بررسی صندوق‌دار، نتیجه بهت اعلام می‌شه. تا تأیید مدیر، امتیاز کسر نمی‌شه."
        )
        if ADMIN_ID:
            try:
                member = query.from_user
                await context.bot.send_message(
                    chat_id=ADMIN_ID,
                    text=f"🔔 درخواست جایزه جدید\nدرخواست: {redemption_id}\nمشتری: {member.full_name}\nشناسه: {uid}\nجایزه: {reward['name']}\nامتیاز: {reward['points']}\nبرای تأیید: /approve {redemption_id}\nبرای رد: /reject {redemption_id}"
                )
            except Exception:
                log.exception("Could not notify admin")
        return

async def pending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("این فرمان فقط برای مدیر باشگاه فعال است.")
        return
    with db() as conn:
        rows = conn.execute("SELECT id, user_id, reward_name, points FROM redemptions WHERE status='pending' ORDER BY id").fetchall()
    if not rows:
        await update.effective_message.reply_text("درخواست جایزه در انتظار بررسی وجود ندارد.")
        return
    lines = ["درخواست‌های در انتظار:"]
    for r in rows:
        lines.append(f"#{r['id']} | مشتری {r['user_id']} | {r['reward_name']} | {r['points']} امتیاز")
    await update.effective_message.reply_text("\n".join(lines))

async def decide_redemption(update: Update, context: ContextTypes.DEFAULT_TYPE, approve: bool):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("این فرمان فقط برای مدیر باشگاه فعال است.")
        return

    if len(context.args) != 1 or not context.args[0].isdigit():
        await update.effective_message.reply_text("مثال: /approve 12")
        return

    rid = int(context.args[0])
    insufficient = False

    with db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT * FROM redemptions WHERE id=?", (rid,)
        ).fetchone()

        if not row or row["status"] != "pending":
            await update.effective_message.reply_text(
                "درخواست پیدا نشد یا قبلاً بررسی شده است."
            )
            return

        if approve:
            balance_row = conn.execute(
                "SELECT COALESCE(SUM(points), 0) AS balance "
                "FROM transactions WHERE user_id=?",
                (row["user_id"],),
            ).fetchone()
            balance = int(balance_row["balance"])
            reserved_row = conn.execute(
                "SELECT COALESCE(SUM(points), 0) AS reserved "
                "FROM redemptions WHERE user_id=? "
                "AND status='pending' AND id<>?",
                (row["user_id"], rid),
            ).fetchone()
            reserved = int(reserved_row["reserved"])
            available = balance - reserved

            if available < row["points"]:
                conn.execute(
                    "UPDATE redemptions SET status='rejected' WHERE id=?",
                    (rid,),
                )
                insufficient = True
            else:
                conn.execute(
                    "INSERT INTO transactions"
                    "(user_id, points, note, created_at, admin_id) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        row["user_id"],
                        -row["points"],
                        f"مصرف جایزه: {row['reward_name']} (درخواست {rid})",
                        now(),
                        update.effective_user.id,
                    ),
                )
                conn.execute(
                    "UPDATE redemptions SET status='approved' "
                    "WHERE id=? AND status='pending'",
                    (rid,),
                )
        else:
            conn.execute(
                "UPDATE redemptions SET status='rejected' "
                "WHERE id=? AND status='pending'",
                (rid,),
            )

    if insufficient:
        await update.effective_message.reply_text(
            "امتیاز مشتری برای این جایزه کافی نیست؛ درخواست رد شد."
        )
        try:
            await context.bot.send_message(
                chat_id=row["user_id"],
                text=(
                    f"درخواست جایزه #{rid} به دلیل کافی نبودن امتیاز رد شد. "
                    "امتیازی کسر نشده است."
                ),
            )
        except Exception:
            log.info("Could not notify redemption user")
        return

    status_text = "تأیید شد" if approve else "رد شد"
    await update.effective_message.reply_text(
        f"درخواست #{rid} {status_text}."
    )

    try:
        msg = (
            f"🎁 درخواست جایزه‌ات {status_text}.\n"
            f"جایزه: {row['reward_name']}\n"
            + (
                f"امتیاز باقی‌مانده: {get_balance(row['user_id'])}"
                if approve else "امتیازی کسر نشده است."
            )
        )
        await context.bot.send_message(
            chat_id=row["user_id"], text=msg
        )
    except Exception:
        log.info("Could not notify redemption user")

async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await decide_redemption(update, context, True)

async def reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await decide_redemption(update, context, False)



async def broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("این فرمان فقط برای مدیر باشگاه فعال است.")
        return
    context.user_data.pop("crm_state", None)
    context.user_data.pop("crm_target_id", None)
    context.user_data["broadcast_waiting"] = True
    context.user_data.pop("broadcast_message_id", None)
    await update.effective_message.reply_text(
        "📣 پیام تبلیغاتی را همین‌جا بفرست؛ متن، عکس، فیلم یا فایل.\n"
        "پس از دریافت پیام، پیش‌نمایش و دکمه‌های تأیید و انصراف نمایش داده می‌شود.\n"
        "برای لغو پیش از ارسال، /cancelbroadcast را بزن."
    )


async def broadcast_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("این فرمان فقط برای مدیر باشگاه فعال است.")
        return
    context.user_data.pop("broadcast_waiting", None)
    context.user_data.pop("broadcast_message_id", None)
    await update.effective_message.reply_text("ارسال تبلیغ لغو شد.")


async def broadcast_capture(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not context.user_data.get("broadcast_waiting"):
        return
    msg = update.effective_message
    if not msg or not (msg.text or msg.photo or msg.video or msg.document):
        await msg.reply_text("لطفاً متن، عکس، ویدئو یا فایل تبلیغاتی بفرست.")
        return
    context.user_data["broadcast_message_id"] = msg.message_id
    context.user_data["broadcast_chat_id"] = msg.chat_id
    context.user_data["broadcast_waiting"] = False
    with db() as conn:
        count = conn.execute("SELECT COUNT(*) AS n FROM members").fetchone()["n"]
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ تأیید ارسال", callback_data="broadcast:confirm")],
        [InlineKeyboardButton("❌ انصراف", callback_data="broadcast:cancel")],
    ])
    await msg.reply_text(
        f"📣 پیش‌نمایش آماده است.\nتعداد اعضای ثبت‌شده: {count}\n"
        "پیام بالا را بررسی کن و برای ارسال یا لغو، یکی از دکمه‌ها را بزن.",
        reply_markup=keyboard,
    )


async def broadcast_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.effective_message.reply_text("این فرمان فقط برای مدیر باشگاه فعال است.")
        return
    message_id = context.user_data.get("broadcast_message_id")
    source_chat = context.user_data.get("broadcast_chat_id")
    if not message_id or not source_chat:
        await update.effective_message.reply_text("پیش‌نویسی وجود ندارد. ابتدا /broadcast را بزن.")
        return

    with db() as conn:
        rows = conn.execute("SELECT user_id FROM members").fetchall()
    await update.effective_message.reply_text(
        f"ارسال شروع شد؛ {len(rows)} عضو بررسی می‌شوند. لطفاً منتظر گزارش نهایی بمان."
    )
    sent = failed = 0
    for row in rows:
        uid = int(row["user_id"])
        try:
            await context.bot.copy_message(
                chat_id=uid,
                from_chat_id=source_chat,
                message_id=message_id,
            )
            sent += 1
            await asyncio.sleep(0.05)
        except TelegramError as exc:
            failed += 1
            log.info("Broadcast failed for user %s: %s", uid, type(exc).__name__)
            await asyncio.sleep(0.1)

    context.user_data.pop("broadcast_message_id", None)
    context.user_data.pop("broadcast_chat_id", None)
    context.user_data.pop("broadcast_waiting", None)
    await update.effective_message.reply_text(
        f"✅ ارسال تبلیغ تمام شد.\nموفق: {sent}\nناموفق: {failed}"
    )


async def broadcast_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.message.reply_text("این قابلیت فقط برای مدیر باشگاه فعال است.")
        return

    if query.data == "broadcast:start":
        await broadcast_start(update, context)
    elif query.data == "broadcast:confirm":
        await broadcast_confirm(update, context)
    elif query.data == "broadcast:cancel":
        await broadcast_cancel(update, context)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    log.error(
        "Unhandled bot error",
        exc_info=(type(context.error), context.error, context.error.__traceback__)
        if context.error else None,
    )


# ===== منوی کافه King =====
CAFE_NAME = "کافه 👑 King"

CAFE_MENU = {
    "food": {
        "title": "🍔 غذا و ساندویچ",
        "items": [
            ("فلافل", 70),
            ("هات‌داگ", 160),
            ("همبرگر", 160),
            ("برگر زغالی", 270),
            ("سیب‌زمینی", 250),
            ("سیب‌زمینی ویژه", 400),
            ("ساندویچ سرد", 160),
        ],
    },
    "pizza": {
        "title": "🍕 پیتزا",
        "items": [
            ("گوشت و قارچ", 390, 700),
            ("مرغ و قارچ", 340, 620),
            ("پپرونی", 320, 490),
            ("مخلوط", 290, 450),
            ("فیله مرغ کبابی", 270, 600),
            ("ژامبون تنوری", 250, 550),
        ],
    },
    "hot": {
        "title": "☕ قهوه و نوشیدنی گرم",
        "items": [
            ("قهوه تک", 100),
            ("قهوه دوبل", 120),
            ("چایی", 30),
            ("هات چاکلت", 140),
            ("لته", 140),
            ("آمریکانو تک", 120),
            ("آمریکانو دوبل", 140),
        ],
    },
    "cold": {
        "title": "🥤 نوشیدنی خنک",
        "items": [
            ("موهیتو", 140),
            ("لیموناد", 140),
        ],
    },
}
# ===== پایان اطلاعات منو =====



async def combined_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg = update.effective_message
    state = context.user_data.get("crm_state")
    if user and is_admin(user.id) and state in ("search", "note") and msg and msg.text:
        await crm_message_handler(update, context)
        return
    await broadcast_capture(update, context)

def main():
    if not BOT_TOKEN:
        raise SystemExit("خطا: مقدار BOT_TOKEN را در متغیرهای محیطی تنظیم کن.")
    init_db()
    init_cart_db(DB_PATH)
    app = Application.builder().token(BOT_TOKEN).build()
    app.bot_data["ai_rewards"] = REWARDS
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("crm", crm_home))
    app.add_handler(CommandHandler("cancel", crm_cancel))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("language", language_command))
    app.add_handler(CommandHandler("points", points))
    app.add_handler(CommandHandler("rewards", rewards))
    app.add_handler(CommandHandler("history", history))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("addpoints", addpoints))
    app.add_handler(CommandHandler("members", members))
    app.add_handler(CommandHandler("pending", pending))
    app.add_handler(CommandHandler("approve", approve))
    app.add_handler(CommandHandler("reject", reject))
    app.add_handler(CommandHandler("broadcast", broadcast_start))
    app.add_handler(CommandHandler("confirmbroadcast", broadcast_confirm))
    app.add_handler(CommandHandler("cancelbroadcast", broadcast_cancel))
    app.add_handler(CallbackQueryHandler(
        broadcast_button, pattern=r"^broadcast:(start|confirm|cancel)$"
    ))
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO | filters.VIDEO | filters.Document.ALL) & ~filters.COMMAND, combined_message_handler))
    app.add_handler(CallbackQueryHandler(language_callback, pattern=r"^lang:(fa|en|ar|ru|zh|es|fr|de|tr|hi)$"))
    app.add_handler(CallbackQueryHandler(language_menu_callback, pattern=r"^lang:menu$"))
    app.add_handler(CallbackQueryHandler(menu_pick_callback, pattern=r"^menu:pick:"))
    app.add_handler(CallbackQueryHandler(menu_callback, pattern=r"^menu:(home|food|pizza|hot|cold)$"))
    app.add_handler(CallbackQueryHandler(invite_callback, pattern=r"^invite$"))
    app.add_handler(CallbackQueryHandler(order_call_callback, pattern=r"^order:call$"))
    app.add_handler(CallbackQueryHandler(crm_callback, pattern=r"^crm:"))
    app.add_handler(CallbackQueryHandler(
        cart_action,
        pattern=r"^cart:(show|add:|qty:|remove:|clear$|checkout$)"
    ))
    app.add_handler(CallbackQueryHandler(redeem_callback))
    app.add_error_handler(error_handler)
    log.info("Cafe loyalty bot is starting...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()



