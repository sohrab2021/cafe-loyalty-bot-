"""Small Telegram Bot API adapter using the Workers fetch runtime."""
import json
from js import fetch
from edgebot.ffi import to_js_object, to_py


async def call(token, method, payload):
    url = f"https://api.telegram.org/bot{token}/{method}"
    init = to_js_object({
        "method": "POST",
        "headers": {"content-type": "application/json"},
        "body": json.dumps(payload, ensure_ascii=False),
    })
    response = await fetch(url, init)
    data = to_py(await response.json())
    if not bool(data.get("ok")):
        raise RuntimeError(f"Telegram API {method} failed with HTTP {response.status}")
    return data.get("result")


async def send_text(token, chat_id, text):
    return await call(token, "sendMessage", {
        "chat_id": int(chat_id),
        "text": str(text)[:4096],
        "disable_web_page_preview": True,
    })


async def copy_message(token, chat_id, from_chat_id, message_id):
    return await call(token, "copyMessage", {
        "chat_id": int(chat_id),
        "from_chat_id": int(from_chat_id),
        "message_id": int(message_id),
    })
