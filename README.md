# ТривогаBot UA

Telegram bot for supplementary public information in Pivdenne, Odesa Oblast: air-alert status from Alerts.in.ua, electricity schedule posts for DTEK queues 3.2 and 5.1, and administrator-controlled channel/group publishing.

> Safety: this bot is not an official warning system and must never replace official alerts. It reports only the administrative scope provided by the source. It does not publish operational tracking or movement details about aerial objects.

## Implemented
- Aiogram 3 bot with private-chat administrator workflow.
- Multiple channel/group destinations registered with `/addchat CHAT_ID`.
- Manual text publishing with a publication audit trail.
- Alerts.in.ua active-alert API polling for Odesa Oblast.
- Only `air_raid` records are labeled as air-raid alerts.
- State changes are posted as new messages; first synchronization stores the baseline without sending a potentially misleading transition.
- Source errors and malformed responses are never converted into an all-clear.
- Explicit oblast/partial scope; no claim that oblast-level data is a Pivdenne-only status.
- SQLite persistence, health history, basic publication statistics.
- Electricity message formatting and outage-duration calculation for queues 3.2 and 5.1.

## Not yet enabled
- Automatic DTEK schedule retrieval. The bot does not scrape or invent schedules.
- Destination subscriptions, complete admin settings, backups, and production deployment.

## Quick start

1. Use Python 3.11+.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`, `ADMIN_IDS`, and `ALERTS_API_KEY`.
3. Install: `python -m pip install -r requirements.txt`.
4. Run: `python main.py`.

Request a personal API token using the form linked from the Alerts.in.ua API documentation: https://devs.alerts.in.ua/contact-us/

The integration calls `GET https://api.alerts.in.ua/v1/alerts/active.json` with the `Authorization: Bearer` header. Polling is limited to at least once per minute to respect provider rate limits. Keep the token in the `ALERTS_API_KEY` secret/environment variable; never commit it. The older `ALERTS_API_TOKEN` variable remains supported as a fallback. If the key is absent, manual bot functions continue to work and automatic alert publishing stays disabled.

## Run with GitHub Actions (free scheduled runner)

The repository includes `.github/workflows/bot.yml`. Add these repository secrets under **Settings → Secrets and variables → Actions**:

- `BOT_TOKEN` — Telegram bot token.
- `ALERTS_API_KEY` — Alerts.in.ua API key.
- `ADMIN_IDS` — numeric Telegram administrator ID (comma-separated if more than one).
- `DESTINATION_CHAT_IDS` — optional comma-separated channel/group IDs (if configured by your deployment).

The scheduled workflow starts every 15 minutes at minutes 07, 22, 37, and 52. Each run stays online for 8 minutes, checks the alert source every 2 minutes, then exits cleanly. This leaves an approximate 7-minute planned pause between runs. GitHub may start scheduled jobs late or occasionally skip them during high load, so this is not a continuous or guaranteed alert channel.

The non-sensitive last alert state is saved in the GitHub Actions cache and restored by the next run, preventing every fresh runner from treating its first API response as a new baseline. The bot also supports `RUN_DURATION_SECONDS` (0 means run indefinitely) and `ALERT_STATE_PATH` (defaults to `data/alert-state.json`). Use **Actions → ТривогаBot UA → Run workflow** to start a run manually.

## Commands
- `/start` — administrator menu.
- `/addchat CHAT_ID` — register a channel or group where the bot is an administrator.
- `/status` — show the last saved Odesa Oblast source state and timestamp.
- `/cancel` — cancel manual publishing.

## Data integrity
- Unknown source state is not treated as an all-clear.
- Provider errors and malformed responses do not trigger status announcements.
- Only active `air_raid` records for Odesa Oblast are included.
- An oblast-level result is not represented as a Pivdenne-specific status.
- State changes create new posts; previous posts are not edited or deleted.
- Manual posts are recorded separately from automatic alert posts.
- This is a supplementary notification bot, not an official warning channel.

## References
- Alerts.in.ua API documentation: https://devs.alerts.in.ua/contact-us/
- DTEK Odesa schedules: https://www.dtek-oem.com.ua/ua/shutdowns

## License

All rights reserved until a license is explicitly selected.
