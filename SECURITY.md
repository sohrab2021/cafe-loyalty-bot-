# Security Policy

## Supported versions

Security fixes are applied to the latest code on the default branch and maintained release branches, if any.

## Reporting a vulnerability

Please do not publish exploitable details in a public issue. Use GitHub's **Report a vulnerability** flow (private Security Advisory) for this repository. Include the affected commit, impact, reproduction steps and a suggested mitigation when possible.

## Operator responsibilities

- Keep `.env` out of Git and never share `BOT_TOKEN`.
- Use a dedicated Telegram administrator account and protect its numeric ID.
- Keep the host OS, Docker and Python dependencies updated.
- Restrict shell and filesystem access to the database and backups.
- Encrypt off-host backups and define a retention policy.
- Rotate the bot token with @BotFather immediately if it is exposed.
- Do not expose SQLite files or backup archives through a public web server.

The bot is self-hosted. Each operator is responsible for host security, access control, backups and compliance with local privacy laws.
