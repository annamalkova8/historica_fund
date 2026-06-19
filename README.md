# Historica Grant Finder Bot

Weekly bot that checks a fixed list of funding sources + does an open web
search, asks Gemini (with Google Search grounding) to evaluate fit against
the Historica project profile, and sends new matches to your Telegram chat.

## What it sends

For each new match, one Telegram message with:
- Name
- Link
- Deadline
- Sum
- Period of funding
- Whether open source publication is required
- Whether scientific articles are required
- List of documents needed for application

It will not repeat a call it has already sent (tracked in `data/seen.json`).

---

## 1. Get your Telegram bot token

1. Open Telegram, search for **@BotFather**, start a chat.
2. Send `/newbot`, follow the prompts (choose a name and a username ending in `bot`).
3. BotFather will give you a token like `123456789:ABCdefGhIJKlmNoPQRstuVwXyz`.
   Save it — this is `TELEGRAM_BOT_TOKEN`.

## 2. Get your chat ID

1. Add your new bot to the Telegram group/chat where you want updates (or just
   message it directly for a personal chat).
2. Send any message in that chat.
3. In a browser, visit:
   `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
   (replace `<YOUR_TOKEN>` with your real token)
4. Look for `"chat":{"id":-123456789, ...}` in the response. That number
   (including the minus sign if it's a group) is your `TELEGRAM_CHAT_ID`.

## 3. Get a Gemini API key

1. Go to https://aistudio.google.com/apikey (Google AI Studio) and sign in
   with the corporate Google account that has Gemini API access.
2. Click **Create API key**, choose the right project if prompted, and copy
   the key. Save it — this is `GEMINI_API_KEY`.
3. Make sure billing/quota is enabled on that project so the bot doesn't get
   blocked by free-tier rate limits once it's running on a schedule. At this
   bot's volume, expected cost is very low to free — see Cost notes below.

## 4. Push this project to GitHub

```bash
cd historica-grant-bot
git init
git add .
git commit -m "Initial grant finder bot"
git branch -M main
git remote add origin <your-empty-github-repo-url>
git push -u origin main
```

## 5. Deploy on Railway

1. In Railway, **New Project → Deploy from GitHub repo** → select this repo.
2. Once the service is created, go to its **Variables** tab and add:
   - `GEMINI_API_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
3. Go to the service's **Settings** tab → **Cron Schedule** → enter a weekly
   schedule, e.g. `0 9 * * 1` (every Monday at 09:00 UTC).
4. Under **Settings → Deploy**, set restart policy to **Never** (already set
   in `railway.toml`, but double check) — cron services must exit on
   completion, not stay running.
5. Trigger a manual deploy once to confirm it runs end-to-end. Check the
   Deploy Logs for output / errors, and check your Telegram chat for messages.

That's it — going forward, Railway will run `python bot.py` on schedule, and
you'll get a Telegram digest every week.

## Editing the source list / project profile

Open `config.py`:
- `SOURCES`: list of fixed funding pages to check every week. Add new ones
  in the same `{"name": ..., "check_url": ..., "notes": ...}` format.
- `EXTRA_SEARCH_QUERIES`: free-text search phrases for catching new calls
  outside the fixed list.
- `PROJECT_PROFILE`: description of Historica used to judge relevance —
  keep this updated as the project or team's legal status changes (e.g.
  once you incorporate as an NGO, or once you have a public repo/demo link,
  since some funders ask for that).

Commit and push changes to GitHub; Railway will redeploy automatically.

## Resetting "seen" history

If you ever want the bot to re-evaluate/re-send everything (e.g. after a big
change to the project profile), delete the contents of `data/seen.json` back
to `{}`, commit, and push.

## Cost notes

- Gemini API: charged per token, plus a per-search-query fee for Google
  Search grounding once you exceed the free quota. As of mid-2026, Gemini 3.x
  models get 5,000 free grounded prompts/month (shared across the Gemini 3
  family), then ~$14 per 1,000 search queries on top of token costs. At this
  bot's volume (~19 sources + a few extra queries, once a week), expect to
  stay within the free grounding quota, with token costs themselves typically
  well under $1/month on `gemini-3.1-flash-lite`. Monitor actual usage in
  Google AI Studio / Cloud Console billing, since pricing can change.
- Railway: cron services only run (and consume Railway usage) during the
  job's execution window, not continuously, so cost should also be minimal
  on Railway's free/starter tier.