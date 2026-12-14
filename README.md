# ТривогаBot UA

Telegram bot for supplementary public information in Pivdenne, Odesa Oblast: verified air-alert status updates, DTEK outage schedule posts for queues 3.2 and 5.1, and administrator-controlled channel/group publishing.

> Safety: this bot is not an official warning system and must never replace official alerts. It must show source timestamps and mark unavailable or stale data as unknown. It must not infer threat direction, proximity, or time-to-impact.

## Features planned

- Aiogram 3 Telegram bot with private-chat administrator workflow.
- Multiple channel/group destinations with per-destination configuration.
- Air-alert source adapter with stale-data protection and event deduplication.
- DTEK schedule adapter boundary; no unofficial scraping or fabricated schedules. Enable only after a documented, permitted data source is configured.
- New Telegram post for every changed electricity schedule; previous posts remain untouched.
- Electricity message format in Ukrainian, including calculated outage duration for queues 3.2 and 5.1.
- SQLite persistence, publication history, health checks, and statistics.

## Quick start

1. Use Python 3.11+.
2. Copy `.env.example` to `.env` and set credentials.
3. Install: `python -m pip install -r requirements.txt`.
4. Run: `python main.py`.

The bot starts in safe/degraded mode when external data credentials are absent. Manual publishing and basic administration can be tested independently. Add the bot as an administrator to each destination with permission to post messages.

## Configuration

See `.env.example`. Never commit `.env`, bot tokens, API keys, or administrator secrets.

## Data integrity

- Unknown source state is not treated as an all-clear.
- Stale or unavailable source data is clearly marked and is not published as current status.
- Event timestamps from the source and receipt timestamps are stored separately.
- Schedule changes create new posts; existing posts are not edited or deleted.
- Manual posts are visually and logically separate from official-source alert notifications.

## License

All rights reserved until a license is explicitly selected.