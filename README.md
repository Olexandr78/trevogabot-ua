# ТривогаBot UA

Telegram bot for supplementary public information in Pivdenne, Odesa Oblast: oblast-level air-alert status updates from alerts.com.ua, DTEK outage schedule posts for queues 3.2 and 5.1, and administrator-controlled channel/group publishing.

> Safety: this bot is not an official warning system and must never replace official alerts. It must show source timestamps and mark unavailable or stale data as unknown. It must not infer threat direction, proximity, or time-to-impact.

## Implemented
- Aiogram 3 bot with private-chat administrator workflow.
- Multiple channel/group destinations registered with `/addchat CHAT_ID`.
- Manual text publishing with a publication audit trail.
- alerts.com.ua Odesa Oblast status polling. State changes are posted as new messages to enabled destinations.
- Source errors and stale provider timestamps are never converted into an all-clear.
- The provider supplies oblast-level states only; the bot never claims an oblast-level result is a Pivdenne-only status.
- SQLite persistence, health history, basic publication statistics.
- Electricity message formatting and outage-duration calculation for queues 3.2 and 5.1.

## Not yet enabled
- Automatic DTEK schedule retrieval. The official DTEK site describes schedules and its official Telegram/Viber bots, but this repository does not yet have a documented, permitted machine-readable integration. The bot therefore does not scrape or invent schedules.
- Destination subscriptions, complete admin settings, backups, and production deployment.

## Quick start

1. Use Python 3.11+.
2. Copy `.env.example` to `.env` and set `BOT_TOKEN`, `ADMIN_IDS`, and (for alert monitoring) `ALERTS_COM_UA_API_KEY`.
3. Install: `python -m pip install -r requirements.txt`.
4. Run: `python main.py`.

The alerts.com.ua API key must be obtained from its provider and kept secret. The integration calls `GET https://alerts.com.ua/api/states/15` with the `X-API-Key` header. Polling is limited to at least once per minute. If the key is absent, automatic alert publishing remains disabled while manual bot functions continue to work.

## Commands
- `/start` — administrator menu.
- `/addchat CHAT_ID` — register a channel or group where the bot is an administrator.
- `/status` — show the last saved Odesa Oblast source state and timestamp.
- `/cancel` — cancel manual publishing.

## Data integrity
- Unknown source state is not treated as an all-clear.
- Provider errors and stale data do not trigger status announcements.
- Provider timestamps and local receipt timestamps are stored separately.
- State changes create new posts; previous posts are not edited or deleted.
- Manual posts are recorded separately from automatic alert posts.
- alerts.com.ua is an unofficial supplementary information source, not a critical-infrastructure dependency.

## References
- alerts.com.ua API description: https://raid.fly.dev/
- DTEK Odesa schedules: https://www.dtek-oem.com.ua/ua/shutdowns

## License

All rights reserved until a license is explicitly selected.
