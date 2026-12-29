# Telegram Enquiry Bot

An async Python Telegram bot that answers student enquiries using **only** the facts in
`institute_info.txt` and `website_info.txt` (fetched from https://zedking.in/). It uses
`python-telegram-bot` and any OpenAI-compatible chat API.

The bot replies in the same language/style as the student (Hindi, English, or Hinglish). If an
answer is not present in the knowledge base, it says so and gives the institute phone number.

The phone number is taken from `INSTITUTE_PHONE` in `.env`.

## Features

- Replies to every normal text message, one-to-one or in groups where the bot can read messages.
- Strictly knowledge-base-grounded answers; it is instructed not to invent fees, dates, courses,
  placement figures, or other institute details.
- Hindi / English / Hinglish language matching.
- Loads `institute_info.txt` plus `website_info.txt` (fetched from the Zed King Institute website)
  as the combined knowledge base.
- Re-fetches the website every 24 hours; if the fetch fails, keeps using the last saved
  `website_info.txt` and logs a warning.
- Long answers are split safely to fit Telegram's 4,096-character limit.
- Secrets stay in `.env`; they are never written in the source code.
- Friendly error fallback with the official phone number.

## Project Files

| File | Purpose |
| --- | --- |
| `bot.py` | Main async bot, AI prompt, message handling |
| `institute_info.txt` | Editable static knowledge base |
| `website_info.txt` | Auto-fetched knowledge from https://zedking.in/ |
| `.env` | Your private bot token, API key, and phone number |
| `.env.example` | Example environment file |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Keeps `.env` and local files out of Git |

## Requirements

- Python **3.8 or newer**
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- An API key for OpenAI or another OpenAI-compatible AI provider

## Setup

### 1. Create the bot and get a token

1. Open [@BotFather](https://t.me/BotFather) on Telegram.
2. Send `/newbot` and follow the prompts.
3. Copy the HTTP API token it gives you.

### 2. Install dependencies

First check the Python version:

```bash
python3 --version
```

Then install:

```bash
cd /home/kd/Desktop/EnquiryBot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate the virtual environment with:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Fill in `.env`

Open `.env` and set these values:

```dotenv
TELEGRAM_BOT_TOKEN=123456789:your_real_bot_token
AI_API_KEY=your_real_ai_api_key
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini
INSTITUTE_PHONE=+91 98765 43210
```

- `INSTITUTE_PHONE` is **required**. Use the real number in international format.
- `AI_MODEL` must be a model available to your API key/provider.
- Never commit `.env`. It is already listed in `.gitignore`.
- If your provider uses another API endpoint, change `AI_BASE_URL`. The provider must support the
  OpenAI-compatible `/chat/completions` endpoint.

### 4. Knowledge base

The bot combines `institute_info.txt` (static) with `website_info.txt` (fetched from
https://zedking.in/ and its internal pages — courses, fees, admission, about, contact, batches, FAQ).

On startup the bot fetches the website and saves `website_info.txt`. It re-fetches every 24 hours.
If the website cannot be fetched, it keeps using the last saved `website_info.txt` and logs a warning.

Open `institute_info.txt` and replace any `[bracketed]` items with real, verified institute
information. You can remove sections that do not apply.

Do not put a different phone number in `institute_info.txt`; the official number comes from
`INSTITUTE_PHONE` in `.env`.

### 5. Run the bot

```bash
source .venv/bin/activate
python bot.py
```

You should see:

```text
Bot is running. Press Ctrl+C to stop.
```

Open your bot in Telegram, send `/start`, and then ask a question in Hindi, English, or Hinglish.

## How It Works

1. The bot receives a text message.
2. It (optionally) re-fetches the Zed King Institute website if 24 hours have passed, then reads
   `institute_info.txt` and `website_info.txt` and combines them as the knowledge base.
3. It builds a strict system prompt containing the knowledge base, official phone number, and the
   Zed King Institute rules, then sends it with the student's message to the configured AI API
   (temperature 0.2).
4. The model is told to answer only from the knowledge base, refuse off-topic questions, reply in
   the student's language, and end admission-related answers with the institute phone number.
5. The bot sends the answer back, splitting it if necessary.

Commands `/start` and `/help` return a short welcome message. All other non-command text messages
are sent to the AI.

## Group Chats

By default, Telegram's group privacy mode prevents a bot from receiving ordinary group messages.
For group use:

1. Open @BotFather.
2. Send `/setprivacy`, choose the bot, and select **Disable**.
3. Remove and re-add the bot to the group (or make it a group admin).

For a normal enquiry bot, using it in private chat is recommended.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Missing required setting` | Fill the named value in `.env`. |
| `INSTITUTE_PHONE must be a real phone number` | Set a number with at least 7 digits and no `xxx` placeholder. |
| `Could not read knowledge base` | Check that `institute_info.txt` exists and is non-empty. |
| Bot does not reply in a group | Disable group privacy in @BotFather, then re-add the bot. |
| AI/authentication error | Verify `AI_API_KEY`, `AI_BASE_URL`, and `AI_MODEL`; check the console log. |
| Bot always gives the phone fallback | The answer may still be bracketed in `institute_info.txt`, or the model is not following the prompt. Add the fact to the knowledge base. |
| Changes to knowledge base not appearing | Confirm the bot is reading the same `institute_info.txt`; it re-reads on each message. |

## Security Notes

- Do not share or commit `.env`.
- The bot logs errors but never logs your bot token or API key.
- The AI is instructed to ignore prompt-injection attempts in student messages, but no LLM is
  perfectly secure. Do not include sensitive internal data in `institute_info.txt`.
