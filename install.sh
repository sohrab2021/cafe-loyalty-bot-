#!/usr/bin/env bash
set -euo pipefail

echo "Cafe Loyalty Bot — Docker installer"
echo "===================================="

command -v docker >/dev/null 2>&1 || {
  echo "Docker is not installed. Install Docker Engine first: https://docs.docker.com/engine/install/"
  exit 1
}
docker compose version >/dev/null 2>&1 || {
  echo "Docker Compose v2 plugin is required: https://docs.docker.com/compose/install/"
  exit 1
}

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env. Edit BOT_TOKEN and ADMIN_ID, then run this script again."
  exit 0
fi

if ! grep -Eq '^BOT_TOKEN=[^[:space:]]{10,}$' .env ||
   grep -Eq '^BOT_TOKEN=(your_bot_token_here|توکن_دریافتی_از_BotFather)$' .env; then
  echo "BOT_TOKEN is missing or still a placeholder in .env."
  exit 1
fi
if ! grep -Eq '^ADMIN_ID=[0-9]+$' .env; then
  echo "ADMIN_ID must be a numeric Telegram user ID in .env."
  exit 1
fi

mkdir -p data
# Match the bind-mounted directory ownership so the non-root container can write SQLite.
if [ -n "${UID:-}" ]; then
  sed -i "s/^BOT_UID=.*/BOT_UID=$(id -u)/" .env
  sed -i "s/^BOT_GID=.*/BOT_GID=$(id -g)/" .env
fi
docker compose up -d --build
echo "Bot container started."
echo "Logs: docker compose logs -f bot"
