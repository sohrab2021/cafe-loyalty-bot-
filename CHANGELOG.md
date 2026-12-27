# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Self-hosted Docker Compose setup with a non-root runtime user.
- Termux installation helper and SQLite backup script.
- Per-customer language preference and ten JSON locale files.
- Ten localized README guides.
- Initial in-bot translation coverage for welcome, main navigation, points, reward headings, history and help; some product/cart/admin copy remains Persian.
- CI checks for Python compilation, tests, critical lint errors and Docker image build.
- English README mission and honest project-status section, plus
  `docs/CUSTOMIZATION.md`: a checklist of the sample cafe data (name, menu,
  prices, rewards, phone number, invite link, QR image) that a new cafe
  must replace before going live.
- Pull request template with the repository's check list.

### Changed
- SQLite data directory is created automatically when needed.
- Existing member, transaction, redemption, CRM, cart and order tables are retained.
- Added a safe SQLite backup-API importer for existing `cafe_club.sqlite3` files.
- Default database path for new installs is `data/loyalty.db`; existing operators should keep their current database path in `DB_PATH`.
- Cloudflare Workers are documented as unsupported by the current long-polling entrypoint without a webhook adapter.
- An unsupported `DEFAULT_LANG` value now falls back to Persian (`fa`)
  instead of pointing at a missing locale file.

### Removed
- Stray duplicate Dependabot configuration under a `.github ` directory
  (with a trailing space in its name), which GitHub ignored; the real
  configuration in `.github/dependabot.yml` is unchanged.
