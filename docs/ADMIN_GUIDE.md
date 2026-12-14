# Administrator setup

1. Create a Telegram bot with BotFather and keep its token private.
2. Copy `.env.example` to `.env`; set `BOT_TOKEN` and your numeric Telegram user ID in `ADMIN_IDS`.
3. Install dependencies and start the bot.
4. Add the bot as an administrator to each channel/group with permission to post.
5. In a private chat, run `/addchat CHAT_ID` for each destination. For public channels, the numeric chat ID is commonly `-100...`; verify it rather than guessing.
6. Use `/start` → `Опубликовать сообщение` to select a destination and send a manual text post.

Only trusted administrators should be configured. Do not share the bot token or commit `.env`.