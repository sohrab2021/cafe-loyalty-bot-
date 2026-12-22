#!/usr/bin/env python3
"""Export the legacy local SQLite database to SQL for a one-time D1 import.

Run locally only. The generated SQL contains customer data; do not commit or share it.
"""
import argparse
import sqlite3
from pathlib import Path

TABLES = {
    "members": ["user_id", "first_name", "username", "joined_at"],
    "transactions": ["id", "user_id", "points", "note", "created_at", "admin_id", "event_id"],
    "redemptions": ["id", "user_id", "reward_id", "reward_name", "points", "status",
                    "created_at", "decided_at", "decided_by", "event_id"],
    "customer_notes": ["id", "user_id", "admin_id", "note", "created_at"],
    "cart_items": ["user_id", "product_key", "product_name", "category", "size",
                   "unit_price_toman", "quantity", "updated_at"],
    "orders": ["id", "order_number", "user_id", "status", "total_toman", "payment_status",
               "pickup_method", "created_at", "updated_at", "event_id"],
    "order_items": ["id", "order_id", "product_key", "product_name", "size",
                    "unit_price_toman", "quantity", "line_total_toman"],
}


def sql_value(value):
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("database", help="Path to the old cafe_club.sqlite3 file")
    parser.add_argument("--output", default="legacy_import.sql")
    args = parser.parse_args()

    source = sqlite3.connect(args.database)
    source.row_factory = sqlite3.Row
    output = ["-- Generated locally from the legacy SQLite database.",
              "-- Contains personal customer data. Keep this file private.",
              "-- D1 enforces foreign keys; rows are emitted parent-first."]

    for table, target_columns in TABLES.items():
        exists = source.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        if not exists:
            continue
        source_columns = {row["name"] for row in source.execute(f"PRAGMA table_info({table})")}
        columns = [name for name in target_columns if name in source_columns]
        if not columns:
            continue
        quoted = ",".join('"' + name + '"' for name in columns)
        rows = source.execute(f'SELECT {quoted} FROM "{table}"')
        for row in rows:
            values = ",".join(sql_value(row[name]) for name in columns)
            output.append(f'INSERT OR IGNORE INTO "{table}" ({quoted}) VALUES ({values});')

    source.close()
    Path(args.output).write_text("\n".join(output) + "\n", encoding="utf-8")
    print(f"Exported SQL to {args.output}. This file contains private customer data.")


if __name__ == "__main__":
    main()
