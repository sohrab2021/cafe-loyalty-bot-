#!/usr/bin/env bash
set -euo pipefail

SOURCE="${1:-cafe_club.sqlite3}"
DEST="${2:-data/loyalty.db}"

if [ ! -f "$SOURCE" ]; then
  echo "Source database not found: $SOURCE"
  exit 1
fi
if [ -e "$DEST" ]; then
  echo "Destination already exists; refusing to overwrite: $DEST"
  exit 1
fi

mkdir -p "$(dirname "$DEST")"
python - "$SOURCE" "$DEST" <<'PY'
import sqlite3
import sys

with sqlite3.connect(sys.argv[1]) as source, sqlite3.connect(sys.argv[2]) as destination:
    source.backup(destination)
PY
echo "Database copied safely to: $DEST"
echo "Set DB_PATH=$DEST in .env before starting the bot."
