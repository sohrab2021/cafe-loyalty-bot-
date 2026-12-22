"""Async D1 data access. No local files or sqlite3 are used in Workers."""
from datetime import datetime, timezone
from edgebot.ffi import to_py


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _rows(result):
    value = to_py(result)
    if isinstance(value, dict):
        return value.get("results", [])
    return []


async def run(env, sql, *params):
    statement = env.DB.prepare(sql)
    if params:
        statement = statement.bind(*params)
    return to_py(await statement.run())


async def first(env, sql, *params):
    statement = env.DB.prepare(sql)
    if params:
        statement = statement.bind(*params)
    value = await statement.first()
    return to_py(value) if value is not None else None


async def all_rows(env, sql, *params):
    statement = env.DB.prepare(sql)
    if params:
        statement = statement.bind(*params)
    return _rows(await statement.all())


async def ensure_member(env, user_id, first_name="", username=""):
    await run(
        env,
        """INSERT INTO members(user_id, first_name, username, joined_at)
           VALUES(?,?,?,?)
           ON CONFLICT(user_id) DO UPDATE SET
             first_name=excluded.first_name, username=excluded.username""",
        int(user_id), first_name or "", username or "", now(),
    )
    return await get_user(env, user_id)


async def get_user(env, user_id):
    return await first(env, "SELECT * FROM members WHERE user_id=? LIMIT 1", int(user_id))


async def get_balance(env, user_id):
    row = await first(
        env, "SELECT COALESCE(SUM(points),0) AS balance FROM transactions WHERE user_id=?",
        int(user_id),
    )
    return int(row["balance"] if row else 0)


async def get_transactions(env, user_id, limit=10):
    limit = max(1, min(int(limit), 50))
    return await all_rows(
        env,
        f"SELECT points,note,created_at FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT {limit}",
        int(user_id),
    )


async def add_points(env, user_id, amount, note, admin_id, event_id):
    if int(amount) == 0:
        raise ValueError("مقدار امتیاز نمی‌تواند صفر باشد.")
    member = await get_user(env, user_id)
    if not member:
        raise ValueError("مشتری عضو باشگاه نیست؛ ابتدا باید /start را اجرا کند.")
    result = await run(
        env,
        """INSERT OR IGNORE INTO transactions
           (user_id,points,note,created_at,admin_id,event_id)
           VALUES(?,?,?,?,?,?)""",
        int(user_id), int(amount), str(note)[:500], now(), int(admin_id), str(event_id),
    )
    inserted = int((result or {}).get("meta", {}).get("changes", 0)) == 1
    return {"inserted": inserted, "balance": await get_balance(env, user_id)}


async def get_redemptions(env, status="pending", limit=30):
    limit = max(1, min(int(limit), 100))
    return await all_rows(
        env,
        f"""SELECT id,user_id,reward_name,points,status,created_at
            FROM redemptions WHERE status=? ORDER BY id LIMIT {limit}""",
        status,
    )


async def create_redemption(env, user_id, reward_id, reward_name, points, event_id):
    # The balance check and reservation happen in one SQL statement so two
    # concurrent requests cannot reserve the same points twice.
    await run(
        env,
        """INSERT OR IGNORE INTO redemptions
           (user_id,reward_id,reward_name,points,status,created_at,event_id)
           SELECT ?,?,?,?,'pending',?,?
           WHERE
             (SELECT COALESCE(SUM(points),0) FROM transactions WHERE user_id=?)
             - (SELECT COALESCE(SUM(points),0) FROM redemptions
                WHERE user_id=? AND status='pending') >= ?""",
        int(user_id), str(reward_id), str(reward_name), int(points), now(), str(event_id),
        int(user_id), int(user_id), int(points),
    )
    row = await first(env, "SELECT id,status FROM redemptions WHERE event_id=? LIMIT 1", str(event_id))
    if not row:
        raise ValueError("امتیاز قابل استفاده برای این جایزه کافی نیست.")
    return row


async def decide_redemption(env, redemption_id, admin_id, approve):
    row = await first(env, "SELECT * FROM redemptions WHERE id=? LIMIT 1", int(redemption_id))
    if not row or row["status"] != "pending":
        return {"changed": False, "reason": "missing_or_decided", "row": row}

    if approve:
        update_stmt = env.DB.prepare(
            """UPDATE redemptions SET status='approved', decided_at=?, decided_by=?
               WHERE id=? AND status='pending'
               AND (SELECT COALESCE(SUM(points),0) FROM transactions
                    WHERE user_id=redemptions.user_id)
                 - (SELECT COALESCE(SUM(points),0) FROM redemptions
                    WHERE user_id=redemptions.user_id AND status='pending'
                      AND id<>redemptions.id) >= redemptions.points"""
        ).bind(now(), int(admin_id), int(redemption_id))
        ledger_stmt = env.DB.prepare(
            """INSERT OR IGNORE INTO transactions
               (user_id,points,note,created_at,admin_id,event_id)
               SELECT user_id, ?, ?, ?, ?, ? FROM redemptions
               WHERE id=? AND status='approved'"""
        ).bind(-int(row["points"]), f"مصرف جایزه: {row['reward_name']} (درخواست {redemption_id})",
               now(), int(admin_id), f"redemption:{int(redemption_id)}:approved", int(redemption_id))
        results = await env.DB.batch([update_stmt, ledger_stmt])
        meta = to_py(results[0]).get("meta", {}) if results else {}
        changed = int(meta.get("changes", 0)) == 1
        latest = await first(env, "SELECT * FROM redemptions WHERE id=? LIMIT 1", int(redemption_id))
        if not changed and latest and latest["status"] == "pending":
            await run(
                env,
                "UPDATE redemptions SET status='rejected',decided_at=?,decided_by=? WHERE id=? AND status='pending'",
                now(), int(admin_id), int(redemption_id),
            )
            latest = await first(env, "SELECT * FROM redemptions WHERE id=? LIMIT 1", int(redemption_id))
            return {"changed": bool(latest and latest["status"] == "rejected"),
                    "reason": "insufficient_points", "row": latest}
        return {"changed": changed, "reason": "ok", "row": latest}

    result = await run(
        env,
        "UPDATE redemptions SET status='rejected',decided_at=?,decided_by=? WHERE id=? AND status='pending'",
        now(), int(admin_id), int(redemption_id),
    )
    latest = await first(env, "SELECT * FROM redemptions WHERE id=? LIMIT 1", int(redemption_id))
    return {"changed": int((result or {}).get("meta", {}).get("changes", 0)) == 1,
            "reason": "ok", "row": latest}

async def add_customer_note(env, user_id, admin_id, note):
    if not await get_user(env, user_id):
        raise ValueError("مشتری پیدا نشد.")
    await run(
        env,
        "INSERT INTO customer_notes(user_id,admin_id,note,created_at) VALUES(?,?,?,?)",
        int(user_id), int(admin_id), str(note)[:2000], now(),
    )


async def get_customer_profile(env, user_id):
    member = await get_user(env, user_id)
    if not member:
        return None
    member["balance"] = await get_balance(env, user_id)
    member["transactions"] = await get_transactions(env, user_id, 8)
    member["redemptions"] = await all_rows(
        env, "SELECT reward_name,points,status,created_at FROM redemptions WHERE user_id=? ORDER BY id DESC LIMIT 5",
        int(user_id),
    )
    member["notes"] = await all_rows(
        env, "SELECT note,created_at FROM customer_notes WHERE user_id=? ORDER BY id DESC LIMIT 5",
        int(user_id),
    )
    return member


async def set_session(env, user_id, state, payload=None):
    import json
    await run(
        env,
        """INSERT INTO user_sessions(user_id,state,payload,updated_at) VALUES(?,?,?,?)
           ON CONFLICT(user_id) DO UPDATE SET state=excluded.state,
           payload=excluded.payload,updated_at=excluded.updated_at""",
        int(user_id), str(state), json.dumps(payload or {}, ensure_ascii=False), now(),
    )


async def get_session(env, user_id):
    import json
    row = await first(env, "SELECT state,payload FROM user_sessions WHERE user_id=? LIMIT 1", int(user_id))
    if not row:
        return None
    try:
        row["payload"] = json.loads(row.get("payload") or "{}")
    except (TypeError, ValueError):
        row["payload"] = {}
    return row


async def clear_session(env, user_id):
    await run(env, "DELETE FROM user_sessions WHERE user_id=?", int(user_id))


async def cart_get(env, user_id):
    items = await all_rows(
        env,
        """SELECT product_key,product_name,category,size,unit_price_toman,quantity
           FROM cart_items WHERE user_id=? ORDER BY rowid""",
        int(user_id),
    )
    return {"items": items, "total_toman": sum(int(x["unit_price_toman"]) * int(x["quantity"]) for x in items)}


async def cart_add(env, user_id, product):
    await run(
        env,
        """INSERT INTO cart_items(user_id,product_key,product_name,category,size,unit_price_toman,quantity,updated_at)
           VALUES(?,?,?,?,?,?,1,?)
           ON CONFLICT(user_id,product_key) DO UPDATE SET quantity=cart_items.quantity+1,updated_at=excluded.updated_at""",
        int(user_id), product["key"], product["name"], product["category"], product["size"],
        int(product["price"]), now(),
    )


async def cart_change(env, user_id, product_key, delta):
    if delta not in (-1, 1):
        raise ValueError("تغییر تعداد نامعتبر است.")
    row = await first(env, "SELECT quantity FROM cart_items WHERE user_id=? AND product_key=? LIMIT 1",
                      int(user_id), str(product_key))
    if not row:
        return False
    if int(row["quantity"]) + delta <= 0:
        await run(env, "DELETE FROM cart_items WHERE user_id=? AND product_key=?", int(user_id), str(product_key))
    else:
        await run(env, "UPDATE cart_items SET quantity=?,updated_at=? WHERE user_id=? AND product_key=?",
                  int(row["quantity"]) + delta, now(), int(user_id), str(product_key))
    return True


async def cart_remove(env, user_id, product_key):
    await run(env, "DELETE FROM cart_items WHERE user_id=? AND product_key=?", int(user_id), str(product_key))


async def cart_clear(env, user_id):
    await run(env, "DELETE FROM cart_items WHERE user_id=?", int(user_id))


async def checkout(env, user_id, event_id):
    cart = await cart_get(env, user_id)
    if not cart["items"]:
        raise ValueError("سبد خرید خالی است.")
    order_number = f"KC-{int(user_id)}-{str(event_id)[-12:]}"
    total = int(cart["total_toman"])
    statements = [
        env.DB.prepare(
            """INSERT OR IGNORE INTO orders(order_number,user_id,status,total_toman,payment_status,pickup_method,created_at,updated_at,event_id)
               VALUES(?,?,'pending_payment',?,'unpaid','not_selected',?,?,?)"""
        ).bind(order_number, int(user_id), total, now(), now(), str(event_id)),
    ]
    for item in cart["items"]:
        statements.append(
            env.DB.prepare(
                """INSERT OR IGNORE INTO order_items(order_id,product_key,product_name,size,unit_price_toman,quantity,line_total_toman)
                   SELECT id,?,?,?,?,?,? FROM orders WHERE order_number=?"""
            ).bind(item["product_key"], item["product_name"], item["size"], int(item["unit_price_toman"]),
                   int(item["quantity"]), int(item["unit_price_toman"]) * int(item["quantity"]), order_number)
        )
    statements.append(env.DB.prepare("DELETE FROM cart_items WHERE user_id=?").bind(int(user_id)))
    await env.DB.batch(statements)
    order = await first(env, "SELECT * FROM orders WHERE order_number=? LIMIT 1", order_number)
    return order


async def claim_update(env, update_id):
    inserted = await run(
        env,
        "INSERT OR IGNORE INTO processed_updates(update_id,status,updated_at) VALUES(?,'processing',?)",
        int(update_id), now(),
    )
    changes = int((inserted or {}).get("meta", {}).get("changes", 0))
    if changes == 1:
        return True
    row = await first(env, "SELECT status,updated_at FROM processed_updates WHERE update_id=? LIMIT 1", int(update_id))
    if not row or row["status"] == "completed":
        return False
    stale = await first(
        env,
        "SELECT CASE WHEN datetime(?) < datetime('now','-5 minutes') THEN 1 ELSE 0 END AS stale",
        row["updated_at"],
    )
    if int((stale or {}).get("stale", 0)) != 1:
        return False
    result = await run(
        env,
        """UPDATE processed_updates SET status='processing',updated_at=?
           WHERE update_id=? AND status='processing' AND updated_at=?""",
        now(), int(update_id), row["updated_at"],
    )
    return int((result or {}).get("meta", {}).get("changes", 0)) == 1


async def complete_update(env, update_id):
    await run(
        env,
        "UPDATE processed_updates SET status='completed',updated_at=? WHERE update_id=?",
        now(), int(update_id),
    )


async def release_update(env, update_id):
    await run(env, "DELETE FROM processed_updates WHERE update_id=? AND status='processing'", int(update_id))


async def update_language(env, user_id, language):
    if language not in ("fa", "en"):
        raise ValueError("زبان پشتیبانی نمی‌شود.")
    await run(env, "UPDATE members SET language=? WHERE user_id=?", language, int(user_id))
    return language



async def list_members(env, limit=100, offset=0):
    limit = max(1, min(int(limit), 500))
    offset = max(0, int(offset))
    return await all_rows(
        env,
        f"SELECT user_id,first_name,username,joined_at FROM members ORDER BY joined_at DESC LIMIT {limit} OFFSET {offset}",
    )


async def get_member_count(env):
    row = await first(env, "SELECT COUNT(*) AS n FROM members")
    return int(row["n"] if row else 0)


async def get_top_members(env, limit=10):
    limit = max(1, min(int(limit), 50))
    return await all_rows(
        env,
        f"""SELECT m.user_id,m.first_name,m.username,
            COALESCE(SUM(t.points),0) AS balance
            FROM members m LEFT JOIN transactions t ON t.user_id=m.user_id
            GROUP BY m.user_id ORDER BY balance DESC,m.joined_at ASC LIMIT {limit}""",
    )


async def get_inactive_members(env, days=30, limit=20):
    days = max(1, min(int(days), 365))
    limit = max(1, min(int(limit), 50))
    return await all_rows(
        env,
        f"""SELECT m.user_id,m.first_name,m.username,m.joined_at,
            COALESCE((SELECT SUM(t.points) FROM transactions t WHERE t.user_id=m.user_id),0) AS balance
            FROM members m
            WHERE NOT EXISTS (
              SELECT 1 FROM transactions tx WHERE tx.user_id=m.user_id
              AND datetime(tx.created_at)>=datetime('now','-{days} days')
            )
            ORDER BY m.joined_at ASC LIMIT {limit}""",
    )


async def get_crm_stats(env):
    return await first(
        env,
        """SELECT
          (SELECT COUNT(*) FROM members) AS total_members,
          (SELECT COUNT(*) FROM members WHERE datetime(joined_at)>=datetime('now','-7 days')) AS joined_7d,
          (SELECT COUNT(*) FROM members WHERE datetime(joined_at)>=datetime('now','-30 days')) AS joined_30d,
          (SELECT COALESCE(SUM(CASE WHEN points>0 THEN points ELSE 0 END),0) FROM transactions) AS points_issued,
          (SELECT COALESCE(SUM(-points),0) FROM transactions WHERE points<0) AS points_spent,
          (SELECT COUNT(*) FROM redemptions WHERE status='pending') AS pending_redemptions"""
    )


async def export_members(env, limit=500):
    limit = max(1, min(int(limit), 500))
    return await all_rows(
        env,
        f"""SELECT m.user_id,m.first_name,m.username,m.joined_at,
            COALESCE(SUM(t.points),0) AS points_balance
            FROM members m LEFT JOIN transactions t ON t.user_id=m.user_id
            GROUP BY m.user_id ORDER BY m.joined_at DESC LIMIT {limit}""",
    )
