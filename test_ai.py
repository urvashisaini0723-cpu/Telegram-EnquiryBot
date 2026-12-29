"""Checks everything the bot needs and prints the exact problem.
Run:  python3 test_ai.py
It never prints your keys or token.
"""
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

SECRET_NAMES = ("TELEGRAM_BOT_TOKEN", "AI_API_KEY", "AI_FALLBACK_API_KEY")
SECRETS = [os.getenv(n, "").strip() for n in SECRET_NAMES]


def safe(text):
    text = str(text)
    for s in SECRETS:
        if s:
            text = text.replace(s, "***")
    return text


def line(ok, text):
    print(("[OK]    " if ok else "[FAIL]  ") + text)


def env(name):
    return os.getenv(name, "").strip()


print("\n=== 1. .env values (only names, no secrets) ===")
for name in (
    "TELEGRAM_BOT_TOKEN", "AI_API_KEY", "AI_BASE_URL", "AI_MODEL", "INSTITUTE_PHONE",
):
    line(bool(env(name)), name + (" is set" if env(name) else " is EMPTY"))
for name in ("AI_FALLBACK_API_KEY", "AI_FALLBACK_BASE_URL", "AI_FALLBACK_MODEL"):
    print("[info]  " + name + (" is set" if env(name) else " is empty (backup AI not used)"))
for name in ("AI_API_KEY", "TELEGRAM_BOT_TOKEN", "AI_FALLBACK_API_KEY"):
    v = os.getenv(name, "")
    if v != v.strip() or " " in v.strip() or '"' in v or "'" in v:
        line(False, name + " has a space or quote in it. Remove it (write KEY=value only).")

print("\n=== 2. bot.py version ===")
bot_file = BASE / "bot.py"
if bot_file.exists():
    code = bot_file.read_text(encoding="utf-8", errors="ignore")
    new = "PROVIDERS" in code and "is_greeting" in code
    line(new, "bot.py is the NEW version" if new else
         "bot.py is an OLD version. Replace it with the new bot.py from the chat.")
    if "Iske liye please hume call kijiye" in code:
        line(False, "bot.py still contains the old 'call kijiye' reply.")
else:
    line(False, "bot.py not found in this folder")

print("\n=== 3. Knowledge files ===")
for fname in ("institute_info.txt", "website_info.txt"):
    f = BASE / fname
    if f.exists():
        words = len(f.read_text(encoding="utf-8", errors="ignore").split())
        line(words > 50, "{}: {} words".format(fname, words))
    else:
        line(False, fname + " not found")

print("\n=== 4. Telegram token ===")
token = env("TELEGRAM_BOT_TOKEN")
if token:
    try:
        r = requests.get("https://api.telegram.org/bot{}/getMe".format(token), timeout=15)
        data = r.json()
        if data.get("ok"):
            line(True, "Token works. Bot username: @" + data["result"]["username"])
        else:
            line(False, "Telegram says: {} (token is wrong or was revoked)".format(
                safe(data.get("description"))))
    except Exception as exc:
        line(False, "Could not reach Telegram: " + safe(exc))


def hint(exc):
    code = getattr(exc, "status_code", None)
    msg = safe(exc).lower()
    if code == 401 or "invalid api key" in msg:
        return "API key is wrong, expired or has a space. Create a new key and paste it again."
    if code == 404 or "not found" in msg or "does not exist" in msg:
        return "Model name is wrong or retired. Copy a current model name from the provider's model list."
    if code == 429 or "rate" in msg or "quota" in msg:
        return "Free limit reached. Wait a little, or use another model/provider."
    if code == 400:
        return "A setting is not accepted by this model (for example AI_REASONING_EFFORT with a Llama model). Remove optional settings."
    if code == 403:
        return "Access denied: this key/model is not allowed for your account or country."
    if "connect" in msg or "resolve" in msg or "timeout" in msg:
        return "Cannot reach the AI server: check AI_BASE_URL and your internet."
    return "See the message above."


def test_ai(label, key, base, model, reasoning):
    print("\n=== 5. AI test: {} (model: {}) ===".format(label, model or "NOT SET"))
    if not key or not model:
        line(False, "key or model is empty, skipped")
        return
    try:
        from openai import OpenAI

        client = OpenAI(api_key=key, base_url=base or None, timeout=30, max_retries=0)
        kwargs = dict(
            model=model,
            messages=[{"role": "user", "content": "Reply with the single word: hello"}],
            max_tokens=300,
        )
        if reasoning:
            kwargs["reasoning_effort"] = reasoning
        t = time.time()
        resp = client.chat.completions.create(**kwargs)
        text = (resp.choices[0].message.content or "").strip()
        line(bool(text), "AI replied in {:.1f}s: {}".format(time.time() - t, safe(text)[:80] or "(empty reply)"))
    except Exception as exc:
        line(False, "{}: {}".format(type(exc).__name__, safe(exc)[:400]))
        print("        -> " + hint(exc))


test_ai("MAIN", env("AI_API_KEY"), env("AI_BASE_URL"), env("AI_MODEL"),
        env("AI_REASONING_EFFORT"))
if env("AI_FALLBACK_API_KEY") and env("AI_FALLBACK_MODEL"):
    test_ai("BACKUP", env("AI_FALLBACK_API_KEY"), env("AI_FALLBACK_BASE_URL"),
            env("AI_FALLBACK_MODEL"), env("AI_FALLBACK_REASONING_EFFORT"))

print("\nDone. Copy everything above and send it (no secrets are printed).\n")