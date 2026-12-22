#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

pkg update -y
pkg install -y python sqlite
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env. Edit BOT_TOKEN and ADMIN_ID, then run this script again."
  exit 0
fi

set -a
. ./.env
set +a
if [ -z "${BOT_TOKEN:-}" ] || [ "$BOT_TOKEN" = "your_bot_token_here" ]; then
  echo "Set BOT_TOKEN in .env first."
  exit 1
fi
if [ -z "${ADMIN_ID:-}" ] || ! [[ "$ADMIN_ID" =~ ^[0-9]+$ ]]; then
  echo "Set numeric ADMIN_ID in .env first."
  exit 1
fi
mkdir -p "$(dirname "${DB_PATH:-data/loyalty.db}")"
echo "Starting bot. Keep Termux running; Android may stop background processes."
exec python bot.py
