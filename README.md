# Telegram Photo Forward Bot

Python Telegram bot built with `python-telegram-bot` 22.x. It receives a user photo and copies it to a private Telegram channel.

## Local Setup

1. Create a bot with `@BotFather`.
2. Copy `.env.example` to `.env`.
3. Add your values:

```env
BOT_TOKEN=your_bot_token_here
CHANNEL_ID=-1003344758155
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Run:

```bash
python bot.py
```

## Railway Deployment

1. Push this project to GitHub.
2. Create a new Railway project.
3. Choose **Deploy from GitHub repo**.
4. In Railway, open your service and go to **Variables**.
5. Add:

```env
BOT_TOKEN=your_bot_token_here
CHANNEL_ID=-1003344758155
```

6. Railway will install `requirements.txt` automatically.
7. Railway will run the worker from `Procfile`:

```text
worker: python bot.py
```

## Telegram Channel Setup

1. Create a private Telegram channel.
2. Add your bot to the channel.
3. Promote it to administrator.
4. Enable **Post Messages**.
5. Use the private channel ID in `CHANNEL_ID`.

For private channel links like:

```text
https://t.me/c/3344758155/2
```

the channel ID is:

```text
-1003344758155
```
