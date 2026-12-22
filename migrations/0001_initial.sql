PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS members (
  user_id INTEGER PRIMARY KEY,
  first_name TEXT NOT NULL DEFAULT '',
  username TEXT NOT NULL DEFAULT '',
  language TEXT NOT NULL DEFAULT 'fa',
  joined_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS transactions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES members(user_id),
  points INTEGER NOT NULL CHECK(points <> 0),
  note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  admin_id INTEGER NOT NULL,
  event_id TEXT UNIQUE
);
CREATE INDEX IF NOT EXISTS idx_transactions_user_created ON transactions(user_id, id DESC);

CREATE TABLE IF NOT EXISTS redemptions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES members(user_id),
  reward_id TEXT NOT NULL,
  reward_name TEXT NOT NULL,
  points INTEGER NOT NULL CHECK(points > 0),
  status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')),
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  decided_at TEXT,
  decided_by INTEGER,
  event_id TEXT UNIQUE
);
CREATE INDEX IF NOT EXISTS idx_redemptions_user_status ON redemptions(user_id, status);
CREATE INDEX IF NOT EXISTS idx_redemptions_status_id ON redemptions(status, id);

CREATE TABLE IF NOT EXISTS customer_notes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES members(user_id),
  admin_id INTEGER NOT NULL,
  note TEXT NOT NULL CHECK(length(note) <= 2000),
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_customer_notes_user ON customer_notes(user_id, id DESC);

CREATE TABLE IF NOT EXISTS cart_items (
  user_id INTEGER NOT NULL REFERENCES members(user_id),
  product_key TEXT NOT NULL,
  product_name TEXT NOT NULL,
  category TEXT NOT NULL,
  size TEXT NOT NULL DEFAULT '',
  unit_price_toman INTEGER NOT NULL CHECK(unit_price_toman > 0),
  quantity INTEGER NOT NULL CHECK(quantity > 0),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY(user_id, product_key)
);

CREATE TABLE IF NOT EXISTS orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  order_number TEXT UNIQUE,
  user_id INTEGER NOT NULL REFERENCES members(user_id),
  status TEXT NOT NULL DEFAULT 'pending_payment',
  total_toman INTEGER NOT NULL CHECK(total_toman >= 0),
  payment_status TEXT NOT NULL DEFAULT 'unpaid',
  pickup_method TEXT NOT NULL DEFAULT 'not_selected',
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  event_id TEXT UNIQUE
);
CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status, id);

CREATE TABLE IF NOT EXISTS order_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
  product_key TEXT NOT NULL,
  product_name TEXT NOT NULL,
  size TEXT NOT NULL DEFAULT '',
  unit_price_toman INTEGER NOT NULL,
  quantity INTEGER NOT NULL CHECK(quantity > 0),
  line_total_toman INTEGER NOT NULL,
  UNIQUE(order_id, product_key)
);

CREATE TABLE IF NOT EXISTS processed_updates (
  update_id INTEGER PRIMARY KEY,
  status TEXT NOT NULL DEFAULT 'processing' CHECK(status IN ('processing','completed')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS user_sessions (
  user_id INTEGER PRIMARY KEY REFERENCES members(user_id) ON DELETE CASCADE,
  state TEXT NOT NULL,
  payload TEXT NOT NULL DEFAULT '{}',
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
