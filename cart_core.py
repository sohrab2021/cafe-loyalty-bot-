"""هسته مستقل سبد خرید کافه King؛ بدون وابستگی به تلگرام."""

import sqlite3
from pathlib import Path
from datetime import datetime, timezone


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


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def format_toman(amount):
    return f"{int(amount):,} تومان"


def connect(db_path):
    path = Path(db_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


class closing_connection:
    """مدیریت تراکنش و بستن قطعی اتصال SQLite."""

    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None

    def __enter__(self):
        self.conn = connect(self.db_path)
        return self.conn.__enter__()

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return self.conn.__exit__(exc_type, exc_value, traceback)
        finally:
            self.conn.close()


def init_cart_db(db_path):
    """فقط جدول‌های جدید را می‌سازد؛ جدول‌های موجود را حذف نمی‌کند."""
    with closing_connection(db_path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS cart_items (
                user_id INTEGER NOT NULL,
                product_key TEXT NOT NULL,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                size TEXT NOT NULL DEFAULT '',
                unit_price_toman INTEGER NOT NULL CHECK(unit_price_toman > 0),
                quantity INTEGER NOT NULL CHECK(quantity > 0),
                updated_at TEXT NOT NULL,
                PRIMARY KEY (user_id, product_key)
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT UNIQUE,
                user_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending_payment',
                total_toman INTEGER NOT NULL CHECK(total_toman >= 0),
                payment_status TEXT NOT NULL DEFAULT 'unpaid',
                pickup_method TEXT NOT NULL DEFAULT 'not_selected',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_key TEXT NOT NULL,
                product_name TEXT NOT NULL,
                size TEXT NOT NULL DEFAULT '',
                unit_price_toman INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                line_total_toman INTEGER NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(id)
            );

            CREATE INDEX IF NOT EXISTS idx_orders_user
                ON orders(user_id, id);

            CREATE INDEX IF NOT EXISTS idx_orders_status
                ON orders(status, id);
        """)


def get_product(category, index, size=""):
    """محصول را از منوی اصلی استخراج می‌کند؛ قیمت ورودی دلخواه نمی‌پذیرد."""
    if category not in CAFE_MENU:
        raise ValueError("دسته محصول نامعتبر است.")

    items = CAFE_MENU[category]["items"]
    if not isinstance(index, int) or not 0 <= index < len(items):
        raise ValueError("شماره محصول نامعتبر است.")

    item = items[index]

    if category == "pizza":
        if size == "single":
            name, price = item[0], item[1]
            size_name = "یک‌نفره"
            key = f"pizza_{index}_single"
        elif size == "double":
            name, price = item[0], item[2]
            size_name = "دونفره"
            key = f"pizza_{index}_double"
        else:
            raise ValueError("اندازه پیتزا باید مشخص باشد.")
    else:
        if size:
            raise ValueError("این محصول اندازه انتخابی ندارد.")
        name, price = item
        size_name = ""
        key = f"{category}_{index}"

    return {
        "key": key,
        "name": name,
        "category": category,
        "size": size_name,
        "price": int(price) * 1000,
    }


def add_item(db_path, user_id, category, index, size=""):
    product = get_product(category, index, size)

    with closing_connection(db_path) as conn:
        conn.execute("""
            INSERT INTO cart_items (
                user_id, product_key, product_name, category, size,
                unit_price_toman, quantity, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            ON CONFLICT(user_id, product_key) DO UPDATE SET
                quantity = cart_items.quantity + 1,
                updated_at = excluded.updated_at
        """, (
            int(user_id), product["key"], product["name"],
            product["category"], product["size"], product["price"], now()
        ))

    return product


def get_cart(db_path, user_id):
    with closing_connection(db_path) as conn:
        rows = conn.execute("""
            SELECT product_key, product_name, category, size,
                   unit_price_toman, quantity
            FROM cart_items
            WHERE user_id = ?
            ORDER BY rowid
        """, (int(user_id),)).fetchall()

    items = [dict(row) for row in rows]
    total = sum(item["unit_price_toman"] * item["quantity"] for item in items)
    return {"items": items, "total_toman": total}


def change_quantity(db_path, user_id, product_key, delta):
    if delta not in (-1, 1):
        raise ValueError("تغییر تعداد باید مثبت یا منفی یک باشد.")

    with closing_connection(db_path) as conn:
        row = conn.execute("""
            SELECT quantity FROM cart_items
            WHERE user_id = ? AND product_key = ?
        """, (int(user_id), product_key)).fetchone()

        if row is None:
            return False

        new_quantity = row["quantity"] + delta
        if new_quantity <= 0:
            conn.execute("""
                DELETE FROM cart_items
                WHERE user_id = ? AND product_key = ?
            """, (int(user_id), product_key))
        else:
            conn.execute("""
                UPDATE cart_items SET quantity = ?, updated_at = ?
                WHERE user_id = ? AND product_key = ?
            """, (new_quantity, now(), int(user_id), product_key))

    return True


def remove_item(db_path, user_id, product_key):
    with closing_connection(db_path) as conn:
        result = conn.execute("""
            DELETE FROM cart_items
            WHERE user_id = ? AND product_key = ?
        """, (int(user_id), product_key))
        return result.rowcount > 0


def clear_cart(db_path, user_id):
    with closing_connection(db_path) as conn:
        conn.execute(
            "DELETE FROM cart_items WHERE user_id = ?",
            (int(user_id),)
        )


def checkout(db_path, user_id):
    """سفارش و ریزاقلام را اتمیک ذخیره می‌کند؛ پرداخت را تأیید نمی‌کند."""
    with closing_connection(db_path) as conn:
        conn.execute("BEGIN IMMEDIATE")

        items = conn.execute("""
            SELECT product_key, product_name, size,
                   unit_price_toman, quantity
            FROM cart_items
            WHERE user_id = ?
            ORDER BY rowid
        """, (int(user_id),)).fetchall()

        if not items:
            raise ValueError("سبد خرید خالی است.")

        total = sum(
            row["unit_price_toman"] * row["quantity"] for row in items
        )
        timestamp = now()

        cursor = conn.execute("""
            INSERT INTO orders (
                user_id, status, total_toman, payment_status,
                pickup_method, created_at, updated_at
            )
            VALUES (?, 'pending_payment', ?, 'unpaid',
                    'not_selected', ?, ?)
        """, (int(user_id), total, timestamp, timestamp))

        order_id = cursor.lastrowid
        order_number = f"KC-{order_id:06d}"

        conn.execute(
            "UPDATE orders SET order_number = ? WHERE id = ?",
            (order_number, order_id)
        )

        for item in items:
            conn.execute("""
                INSERT INTO order_items (
                    order_id, product_key, product_name, size,
                    unit_price_toman, quantity, line_total_toman
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                item["product_key"],
                item["product_name"],
                item["size"],
                item["unit_price_toman"],
                item["quantity"],
                item["unit_price_toman"] * item["quantity"],
            ))

        conn.execute(
            "DELETE FROM cart_items WHERE user_id = ?",
            (int(user_id),)
        )

    return {
        "id": order_id,
        "order_number": order_number,
        "total_toman": total,
        "status": "pending_payment",
        "payment_status": "unpaid",
    }


def get_order(db_path, user_id, order_number):
    with closing_connection(db_path) as conn:
        order = conn.execute("""
            SELECT * FROM orders
            WHERE user_id = ? AND order_number = ?
        """, (int(user_id), order_number)).fetchone()

        if order is None:
            return None

        items = conn.execute("""
            SELECT product_name, size, unit_price_toman,
                   quantity, line_total_toman
            FROM order_items WHERE order_id = ?
            ORDER BY id
        """, (order["id"],)).fetchall()

    result = dict(order)
    result["items"] = [dict(item) for item in items]
    return result
