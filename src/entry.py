"""Cloudflare Python Worker entry point for Telegram webhooks."""
import json
import logging
from workers import Response, WorkerEntrypoint
from .bot import build_bot
from . import db

log = logging.getLogger("cafe-loyalty-worker")


class Default(WorkerEntrypoint):
    def __init__(self, ctx, env):
        super().__init__(ctx, env)
        self.bot = build_bot(env.BOT_TOKEN)
        self.bot.env(env).ctx(ctx)

    async def fetch(self, request):
        if request.method == "GET":
            return Response("cafe-loyalty-bot is running", status=200)
        if request.method != "POST":
            return Response("Method Not Allowed", status=405)

        expected = getattr(self.env, "WEBHOOK_TOKEN", "")
        supplied = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if not expected or not supplied or supplied != expected:
            return Response("Unauthorized", status=401)

        try:
            update = await request.json()
            update_id = int(update["update_id"])
        except (ValueError, TypeError, KeyError):
            return Response("Bad Request", status=400)

        try:
            claimed = await db.claim_update(self.env, update_id)
            if not claimed:
                return Response('{"ok":true,"duplicate":true}', status=200,
                                headers={"content-type": "application/json"})
            await self.bot.process_update(update)
            await db.complete_update(self.env, update_id)
            return Response('{"ok":true}', status=200,
                            headers={"content-type": "application/json"})
        except Exception:
            log.exception("Telegram update processing failed; update_id=%s", update_id)
            try:
                await db.release_update(self.env, update_id)
            except Exception:
                log.exception("Could not release failed update claim")
            return Response('{"ok":false}', status=500,
                            headers={"content-type": "application/json"})
