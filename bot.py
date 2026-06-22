"""
Historica Grant Finder Bot
---------------------------
Weekly job:
1. For each fixed source in config.SOURCES, ask Gemini (with Google Search
   grounding) to check for currently open calls relevant to PROJECT_PROFILE.
2. Also run free-text web searches (config.EXTRA_SEARCH_QUERIES) to catch new
   opportunities not on the fixed list.
3. De-duplicate against data/seen.json (so repeats aren't sent every week).
4. Send each new match to Telegram, formatted per the agreed template.

Run with: python bot.py
Designed to be triggered weekly by Railway's Cron Schedule.
"""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import requests
from google import genai
from google.genai.types import Tool, GoogleSearch, GenerateContentConfig

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import config

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

DATA_DIR = Path(__file__).parent / "data"
SEEN_FILE = DATA_DIR / "seen.json"

_client = None  # lazily created in main(), after require_env() has run


def get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def require_env():
    missing = [
        name
        for name, val in [
            ("GEMINI_API_KEY", GEMINI_API_KEY),
            ("TELEGRAM_BOT_TOKEN", TELEGRAM_BOT_TOKEN),
            ("TELEGRAM_CHAT_ID", TELEGRAM_CHAT_ID),
        ]
        if not val
    ]
    if missing:
        print(f"ERROR: missing required environment variables: {', '.join(missing)}")
        sys.exit(1)


def load_seen():
    DATA_DIR.mkdir(exist_ok=True)
    if SEEN_FILE.exists():
        try:
            return json.loads(SEEN_FILE.read_text())
        except json.JSONDecodeError:
            return {}
    return {}


def save_seen(seen):
    DATA_DIR.mkdir(exist_ok=True)
    SEEN_FILE.write_text(json.dumps(seen, indent=2, ensure_ascii=False))


def make_key(item):
    """Stable dedupe key: name + link, lowercased."""
    name = (item.get("name") or "").strip().lower()
    link = (item.get("link") or "").strip().lower()
    return f"{name}|{link}"


SYSTEM_PROMPT = f"""You are a research assistant helping a small open-source project
find grant funding. Here is the project's profile:

{config.PROJECT_PROFILE}

You have access to Google Search grounding. Use it to find CURRENTLY OPEN funding
calls (open calls, grants, RFPs) that this project could realistically apply to.

For each genuinely relevant and currently open call you find, output a JSON object
with exactly these fields:
- "name": name of the funding program/call
- "link": direct URL to the call or application page
- "deadline": deadline date, or "rolling" if continuous, or "unknown" if not stated
- "sum": amount of funding available (range or max), or "unknown"
- "period": funding period/duration (e.g. "12 months"), or "unknown"
- "open_source_required": "yes", "no", or "unclear"
- "scientific_articles_required": "yes", "no", or "unclear"
- "consortium_required": "yes" if the call structurally requires multiple partner
  organizations (e.g. requires X partners from Y different countries, or is clearly
  designed for university/museum/city consortia), "no" if a small team or single
  organization can realistically apply alone, "unclear" if not stated explicitly
- "documents_required": short list of documents typically needed for application
  (e.g. ["project proposal", "budget", "CVs of team"]), or ["unknown"]
- "relevance_note": one sentence on why this fits the project profile. If
  consortium_required is "yes", explicitly mention that a lead/partner organization
  would be needed since the project is only a 3-person team.

IMPORTANT RULES:
- Only include calls that are CURRENTLY OPEN for submissions (not closed, not "coming soon"
  unless applications are already being accepted).
- Do not invent or guess deadlines, sums, or links. If genuinely unknown, say "unknown".
- Do not include a call if you are not reasonably confident it is currently accepting
  applications.
- Respond with ONLY a JSON array of these objects, nothing else - no markdown fences,
  no preamble, no explanation text. If you find no relevant open calls, respond with
  exactly: []
"""


def call_gemini_with_search(user_prompt):
    """Call Gemini with Google Search grounding enabled. Returns the response text."""
    client = get_client()
    google_search_tool = Tool(google_search=GoogleSearch())

    full_prompt = f"{SYSTEM_PROMPT}\n\n---\n\n{user_prompt}"

    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=full_prompt,
        config=GenerateContentConfig(
            tools=[google_search_tool],
            temperature=0.2,
        ),
    )

    text_parts = []
    if response.candidates:
        for part in response.candidates[0].content.parts:
            if getattr(part, "text", None):
                text_parts.append(part.text)
    return "\n".join(text_parts).strip()


def extract_json_array(text):
    """Be forgiving: strip markdown fences if the model adds them anyway, find the array."""
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    # Find first '[' and last ']' to isolate the array if there's stray text.
    start = text.find("[")
    end = text.rfind("]")
    if start == -1 or end == -1 or end < start:
        return []
    candidate = text[start : end + 1]
    try:
        return json.loads(candidate)
    except json.JSONDecodeError as e:
        print(f"WARNING: failed to parse JSON from model output: {e}")
        print(f"Raw candidate was: {candidate[:500]}")
        return []


def check_fixed_source(source):
    applicant_hint = {
        "solo": "This source is generally solo/small-team applicable.",
        "consortium": "This source generally REQUIRES a multi-organization consortium to apply "
                      "(e.g. universities, museums, cities as partners) — flag consortium_required "
                      "accordingly unless a specific call/track says otherwise.",
        "either": "This source has a mix of solo-applicable and consortium-required tracks/calls — "
                  "judge consortium_required per specific call you find.",
    }.get(source.get("applicant_type", "either"), "")

    prompt = f"""Check this specific funding source for currently open calls relevant
to our project profile:

Source name: {source['name']}
URL to check: {source['check_url']}
Notes about this source: {source.get('notes', '')}
Applicant type hint: {applicant_hint}

Search the web (including that URL and related pages on the same site) to find
any open call currently being accepted there. Follow the output format rules
from your instructions exactly."""
    raw = call_gemini_with_search(prompt)
    return extract_json_array(raw)


def check_extra_queries():
    queries_block = "\n".join(f"- {q}" for q in config.EXTRA_SEARCH_QUERIES)
    prompt = f"""Search the web for new funding opportunities NOT necessarily tied to
any specific organization, using these search angles as a starting point:

{queries_block}

Look for open calls, grants, or RFPs relevant to our project profile that are
CURRENTLY open for applications. Follow the output format rules from your
instructions exactly."""
    raw = call_gemini_with_search(prompt)
    return extract_json_array(raw)


def format_message(item):
    docs = item.get("documents_required") or ["unknown"]
    if isinstance(docs, list):
        docs_str = "\n".join(f"  • {d}" for d in docs)
    else:
        docs_str = f"  • {docs}"

    consortium = (item.get("consortium_required") or "unclear").lower()
    if consortium == "yes":
        consortium_line = "⚠️ *Consortium required:* YES — needs partner org(s) (university/museum/city), we can't apply alone\n"
    elif consortium == "no":
        consortium_line = "*Consortium required:* No — solo/small-team applicable\n"
    else:
        consortium_line = "*Consortium required:* unclear — check the call details\n"

    return (
        f"🔔 *New funding opportunity*\n\n"
        f"*Name:* {item.get('name', 'unknown')}\n"
        f"*Link:* {item.get('link', 'unknown')}\n"
        f"*Deadline:* {item.get('deadline', 'unknown')}\n"
        f"*Sum:* {item.get('sum', 'unknown')}\n"
        f"*Period of funding:* {item.get('period', 'unknown')}\n"
        f"*Open source required:* {item.get('open_source_required', 'unclear')}\n"
        f"*Scientific articles required:* {item.get('scientific_articles_required', 'unclear')}\n"
        f"{consortium_line}"
        f"*Documents needed:*\n{docs_str}\n\n"
        f"_{item.get('relevance_note', '')}_"
    )


def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False,
    }
    resp = requests.post(url, json=payload, timeout=30)
    if resp.status_code != 200:
        print(f"WARNING: Telegram send failed ({resp.status_code}): {resp.text}")
    return resp.status_code == 200


def send_summary_start():
    send_telegram_message("🔎 Weekly funding scan started…")


def send_summary_end(new_count, checked_count):
    send_telegram_message(
        f"✅ Weekly funding scan complete.\n"
        f"Checked {checked_count} source(s)/queries, found {new_count} new opportunity(ies)."
    )


def run_connectivity_test():
    """Fast sanity check: confirms GEMINI_API_KEY and Telegram credentials both
    work, without running the full 19-source scan. Use --test for this."""
    print("=== Connectivity test ===")

    print("\n[1/2] Testing Gemini API + Google Search grounding...")
    try:
        raw = call_gemini_with_search(
            "Search the web and tell me: what is today's date? "
            "Respond with exactly: [] (just the literal text, since this is only "
            "a connectivity test and not a real funding search)."
        )
        print(f"  OK - Gemini responded ({len(raw)} chars). Sample: {raw[:120]!r}")
        gemini_ok = True
    except Exception as e:
        print(f"  FAILED - Gemini API error: {e}")
        gemini_ok = False

    print("\n[2/2] Testing Telegram bot...")
    try:
        ok = send_telegram_message(
            "🧪 Test message from Historica Grant Finder Bot - if you see this, "
            "Telegram credentials are working correctly."
        )
        print("  OK - Telegram message sent, check your chat." if ok else "  FAILED - see warning above.")
        telegram_ok = ok
    except Exception as e:
        print(f"  FAILED - Telegram error: {e}")
        telegram_ok = False

    print("\n=== Result ===")
    if gemini_ok and telegram_ok:
        print("Both Gemini and Telegram are working. You're good to run the real scan.")
    else:
        print("One or more checks failed - fix the issue above before relying on the weekly cron.")
        sys.exit(1)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Historica Grant Finder Bot - finds open funding calls and sends them to Telegram."
    )
    parser.add_argument(
        "--test", action="store_true",
        help="Run a fast connectivity test only (Gemini + Telegram), no full scan."
    )
    parser.add_argument(
        "--ignore-seen", action="store_true",
        help="Run the full scan but ignore data/seen.json, so already-sent items are sent again. "
             "Useful to confirm the pipeline produces real output right now."
    )
    parser.add_argument(
        "--limit", type=int, default=None,
        help="Only check the first N fixed sources (faster smoke test). Extra queries still run."
    )
    parser.add_argument(
        "--source", type=str, default=None,
        help="Only check the one fixed source whose name contains this text (case-insensitive)."
    )
    parser.add_argument(
        "--skip-extra", action="store_true",
        help="Skip the open-ended extra search queries (faster, fixed-sources-only run)."
    )
    return parser.parse_args()


def main():
    args = parse_args()
    require_env()

    if args.test:
        run_connectivity_test()
        return

    seen = {} if args.ignore_seen else load_seen()
    all_new_items = []
    checked_count = 0

    sources = config.SOURCES
    if args.source:
        needle = args.source.lower()
        sources = [s for s in sources if needle in s["name"].lower()]
        if not sources:
            print(f"No source found matching '{args.source}'. Available sources:")
            for s in config.SOURCES:
                print(f"  - {s['name']}")
            sys.exit(1)
    if args.limit is not None:
        sources = sources[: args.limit]

    if args.ignore_seen:
        print("NOTE: --ignore-seen is set, dedup history will not be used or updated this run.\n")

    print(f"Checking {len(sources)} fixed source(s)...")
    for source in sources:
        print(f"  - {source['name']}")
        try:
            items = check_fixed_source(source)
        except Exception as e:
            print(f"    ERROR checking {source['name']}: {e}")
            items = []
        checked_count += 1
        for item in items:
            key = make_key(item)
            if key not in seen:
                all_new_items.append(item)
                seen[key] = {"first_seen": time.strftime("%Y-%m-%d"), "source": source["name"]}
        time.sleep(1)  # be polite between calls

    if not args.skip_extra:
        print("Running extra open-ended search queries...")
        try:
            extra_items = check_extra_queries()
        except Exception as e:
            print(f"  ERROR running extra queries: {e}")
            extra_items = []
        checked_count += 1
        for item in extra_items:
            key = make_key(item)
            if key not in seen:
                all_new_items.append(item)
                seen[key] = {"first_seen": time.strftime("%Y-%m-%d"), "source": "web search"}

    print(f"Found {len(all_new_items)} new item(s).")

    if all_new_items:
        send_telegram_message(
            f"🔎 Funding scan: found {len(all_new_items)} new opportunity(ies)."
        )
        for item in all_new_items:
            send_telegram_message(format_message(item))
            time.sleep(1)
    else:
        send_telegram_message("🔎 Funding scan: no new opportunities found this run.")

    if not args.ignore_seen:
        save_seen(seen)
    else:
        print("NOTE: --ignore-seen was set, data/seen.json was NOT updated.")
    print("Done.")


if __name__ == "__main__":
    main()