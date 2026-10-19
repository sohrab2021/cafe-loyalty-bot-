import os
import logging
import httpx

from telegram import Update
from telegram.ext import ContextTypes

log = logging.getLogger("cafe-club.ai")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


async def ai_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    user = update.effective_user

    if not message or not message.text or not user:
        return

    admin_raw = os.getenv("ADMIN_ID", "").strip()
    is_admin = admin_raw.isdigit() and user.id == int(admin_raw)

    # هنگام تهیه پیام تبلیغاتی، پیام مدیر نباید به هوش مصنوعی برود.
    if is_admin and context.user_data.get("broadcast_waiting"):
        return

    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()

    if not api_key:
        await message.reply_text(
            "دستیار هوشمند موقتاً در دسترس نیست. لطفاً بعداً دوباره امتحان کن."
        )
        return

    rewards = context.bot_data.get("ai_rewards", {})
    reward_lines = [
        f"- {item['name']}: {item['points']} امتیاز"
        for item in rewards.values()
    ]

    cafe_info = "\n".join(reward_lines) if reward_lines else "اطلاعات جوایز هنوز ثبت نشده است."

    system_prompt = (
        "تو دستیار فارسی‌زبان یک کافه و باشگاه مشتریان تلگرامی هستی. "
        "مودب، صمیمی، مفید و مختصر پاسخ بده. "
        "به پرسش‌های عمومی نیز پاسخ بده. "
        "درباره کافه فقط از اطلاعات تأییدشده زیر استفاده کن و "
        "قیمت، آدرس، ساعت کاری یا قوانین نامشخص را حدس نزن. "
        "برای دیدن امتیاز شخصی، کاربر را به فرمان /points راهنمایی کن؛ "
        "به اطلاعات خصوصی حساب مشتری دسترسی نداری. "
        "برای دیدن جوایز و امتیاز لازم از فرمان /rewards استفاده شود.\n\n"
        f"جوایز ثبت‌شده باشگاه:\n{cafe_info}"
    )

    history = context.user_data.setdefault("ai_history", [])
    history.append({"role": "user", "content": message.text})

    # نگهداری حداکثر 10 پیام اخیر برای محدودکردن مصرف توکن
    history[:] = history[-10:]

    payload = {
        "model": "openrouter/free",
        "messages": [
            {"role": "system", "content": system_prompt},
            *history,
        ],
        "max_tokens": 350,
    }

    try:
        timeout = httpx.Timeout(45.0, connect=10.0)

        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                OPENROUTER_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        answer = data["choices"][0]["message"]["content"]

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Empty AI response")

        history.append({"role": "assistant", "content": answer})
        history[:] = history[-10:]

        await message.reply_text(answer.strip())

    except httpx.TimeoutException:
        if history and history[-1].get("role") == "user":
            history.pop()
        await message.reply_text(
            "پاسخ هوش مصنوعی کمی طول کشید. لطفاً دوباره امتحان کن."
        )

    except httpx.HTTPStatusError as exc:
        if history and history[-1].get("role") == "user":
            history.pop()
        log.warning("OpenRouter HTTP error: %s", exc.response.status_code)
        await message.reply_text(
            "سرویس هوش مصنوعی فعلاً پاسخ نمی‌دهد. کمی بعد دوباره امتحان کن."
        )

    except Exception:
        if history and history[-1].get("role") == "user":
            history.pop()
        log.exception("AI assistant request failed")
        await message.reply_text(
            "هنگام دریافت پاسخ مشکلی پیش آمد. لطفاً دوباره امتحان کن."
        )
