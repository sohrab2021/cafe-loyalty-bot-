#!/usr/bin/env bash
set -euo pipefail

DB_PATH="${DB_PATH:-data/loyalty.db}"
if [ -f .env ]; then
  configured="$(sed -n 's/^DB_PATH=//p' .env | tail -n 1)"
  [ -n "$configured" ] && DB_PATH="$configured"
fi
if [ ! -f "$DB_PATH" ]; then
  echo "Database not found: $DB_PATH"
  exit 1
fi

mkdir -p backups
stamp="$(date -u +%Y%m%d-%H%M%S)"
target="backups/loyalty-$stamp.db"
python - "$DB_PATH" "$target" <<'PY'
import sqlite3
import sys

with sqlite3.connect(sys.argv[1]) as source, sqlite3.connect(sys.argv[2]) as destination:
    source.backup(destination)
PY
echo "Backup created: $target"
