# Roadmap

## Implemented
- Aiogram 3 bot, administrator allow-list, SQLite persistence, and manual channel/group publishing.
- Destination registration and publication audit records.
- Alerts.in.ua active-alert API adapter for Odesa Oblast using Bearer-token authentication.
- Only active `air_raid` records are treated as air-raid alerts.
- Automatic polling, state-change announcements, source-health records, and no false all-clear on API errors or malformed data.
- First successful synchronization stores the initial state without announcing a possibly misleading transition.
- Explicit oblast/partial scope; no claim of a Pivdenne-specific status.
- Electricity schedule formatter and duration calculation for queues 3.2 and 5.1.

## Remaining
1. Add destination enable/disable and per-destination event subscriptions.
2. Add a documented, permitted DTEK machine-readable schedule source before enabling automatic schedule posts.
3. Add full admin workflows, backups, deployment files, and operational monitoring.
4. Expand integration tests and verify the bot against a real Telegram test channel.

All automated public-safety posts must include source attribution and timestamps. Unknown is not equivalent to safe/all-clear. The bot is supplementary and must not replace official warning systems.
