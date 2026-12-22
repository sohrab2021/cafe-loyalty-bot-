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
sqlite3 "$DB_PATH" ".backup '$target'"
echo "Backup created: $target"
