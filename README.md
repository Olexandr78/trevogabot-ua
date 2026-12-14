# ТривогаBot UA

Telegram bot for supplementary public information in Pivdenne, Odesa Oblast: verified air-alert status updates, DTEK outage schedule posts for queues 3.2 and 5.1, and administrator-controlled channel/group publishing.

> Safety: this bot is not an official warning system and must never replace official alerts. It must show source timestamps and mark unavailable or stale data as unknown. It must not infer threat direction, proximity, or time-to-impact.

## Implemented
- Aiogram 3 bot with private-chat administrator workflow.
- Multiple channel/group destinations registered with `/addchat CHAT_ID`.
- Manual text publishing with a publication audit trail.
- Alerts.in.ua active-alert polling for Odesa Oblast. State changes are posted as new messages to enabled destinations.
- Source errors are recorded as health failures and never converted into an all-clear.
- Oblast-wide alerts are distinguished from partial raion/community records; the bot never claims an oblast-level result is a Pivdenne-only status.
- SQLite persistence, health history, basic publication statistics.
- Electricity message formatting and outage-duration calculation for queues 3.2 and 5.1.

## Not yet enabled
- Automatic DTEK schedule retrieval. The official DTEK site describes schedules and its official Telegram/Viber bots, but this repository does not yet have a documented, permitted machine-readable integration. The bot therefore does not scrape or invent schedules.
- Destination subscriptions, complete admin settings, backups, and production deployment.

## Quick start

1. Use Python 3.11+.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`, `ADMIN_IDS`, and (for alert monitoring) `ALERTS_API_TOKEN`.
3. Install: `python -m pip install -r requirements.txt`.
4. Run: `python main.py`.

The Alerts.in.ua token must be requested from its provider and kept secret. Polling is limited to at least once per minute. If the token is absent, automatic alert publishing remains disabled while manual bot functions continue to work.

## Commands
- `/start` — administrator menu.
- `/addchat CHAT_ID` — register a channel or group where the bot is an administrator.
- `/status` — show the last saved Odesa Oblast source state and timestamp.
- `/cancel` — cancel manual publishing.

## Data integrity
- Unknown source state is not treated as an all-clear.
- Provider errors do not trigger status announcements.
- Source timestamps and local receipt timestamps are stored separately.
- State changes create new posts; previous posts are not edited or deleted.
- Manual posts are recorded separately from automatic alert posts.
- Alerts.in.ua is supplementary information, not a critical-infrastructure dependency.

## Official references
- Alerts.in.ua API documentation: https://devs.alerts.in.ua/wsdl
- DTEK Odesa schedules: https://www.dtek-oem.com.ua/ua/shutdowns

## License

All rights reserved until a license is explicitly selected.
