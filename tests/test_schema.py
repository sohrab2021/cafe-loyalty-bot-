import sqlite3
from pathlib import Path


def test_d1_schema_executes_and_preserves_required_tables():
    sql = Path("migrations/0001_initial.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    conn.executescript(sql)
    tables = {
        row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    assert {
        "members", "transactions", "redemptions", "customer_notes",
        "cart_items", "orders", "order_items", "processed_updates",
        "user_sessions",
    }.issubset(tables)


def test_transaction_event_id_is_unique():
    sql = Path("migrations/0001_initial.sql").read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    conn.executescript(sql)
    conn.execute("INSERT INTO members(user_id) VALUES(7)")
    conn.execute(
        "INSERT INTO transactions(user_id,points,admin_id,event_id) VALUES(7,10,1,'evt-1')"
    )
    try:
        conn.execute(
            "INSERT INTO transactions(user_id,points,admin_id,event_id) VALUES(7,10,1,'evt-1')"
        )
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("event_id must be unique")
