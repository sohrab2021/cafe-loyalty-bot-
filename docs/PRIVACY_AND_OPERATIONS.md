# Privacy and Operations

This guide is for cafe operators self-hosting the loyalty bot. It does not replace legal advice or a privacy notice for customers.

## Customer data to minimize

Collect only the data required to operate loyalty points, rewards, carts, and orders. Avoid storing unnecessary profile details, precise location, payment credentials, or free-text notes about customers.

Before launch, record:

- what customer data is stored;
- why each field is needed;
- who can access it;
- how long it is retained;
- how a customer can request correction or deletion.

## Secrets

- Keep the Telegram bot token and other credentials in environment variables or a secret manager.
- Never commit a real `.env` file, bot token, database export, or customer list.
- Rotate the bot token immediately if it is exposed, then restart the service with the new token.
- Use separate test and production bots and databases.

## Backup and restore

- Back up the production database on a schedule appropriate for order and points activity.
- Encrypt backups and store at least one copy outside the bot host.
- Test restoration into a separate environment; an untested backup is not a recovery plan.
- Record the restore date, backup version, and operator in an operations log without customer data.

## Logs and support

- Do not log bot tokens, full customer messages, phone numbers, or order details unless there is a documented operational need.
- Limit log retention and restrict access to operators who need it.
- When sharing logs for support, redact customer identifiers and secrets first.

## Incident checklist

1. Stop further exposure and preserve relevant logs.
2. Rotate exposed tokens and credentials.
3. Identify affected customers and data fields.
4. Restore from a known-good backup if data integrity is in doubt.
5. Notify affected customers and authorities when required by applicable law.
6. Record corrective actions before returning to normal operation.
