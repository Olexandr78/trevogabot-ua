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

## GitHub Actions runner

The repository includes a scheduled runner at `.github/workflows/bot.yml`. It starts the bot for four minutes every five minutes and can also be started manually from the Actions tab. Scheduled starts may be delayed by GitHub.

Configure these repository Actions secrets under Settings -> Secrets and variables -> Actions:
- `BOT_TOKEN`
- `ALERTS_API_KEY`
- `ADMIN_IDS` (comma-separated Telegram numeric user IDs)
- `DESTINATION_CHAT_IDS` (comma-separated channel/group chat IDs; the bot must be an administrator there)

Only the small alert-state JSON file is persisted through Actions cache. The SQLite database and destinations added with `/addchat` are temporary on GitHub-hosted runners. Use `DESTINATION_CHAT_IDS` for destinations that must remain configured between runs. Manual bot commands are available only while a runner is online. The cache is best-effort and may be evicted, so after cache loss the next run stores a fresh baseline without announcing a transition. This is not continuous hosting and must not replace official alert channels.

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

For GitHub Actions, create a repository Actions secret named `ALERTS_API_KEY` and map it into the process environment as `ALERTS_API_KEY: ${{ secrets.ALERTS_API_KEY }}` in the workflow. A repository secret is not automatically exposed to a running Python process unless the deployment/workflow passes it through.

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
