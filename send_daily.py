#!/usr/bin/env python3
"""Send one daily message to a WhatsApp group through Green API.

Each morning: "Good Morning Team!", a motivating line, a Quote of the Day with
its author, and a closing line, picked from the files in messages/ (one per
line). Lists are walked day by day, so a quote doesn't repeat for 60 days.

Settings come from environment variables (GitHub Secrets), never the code:
  GREEN_API_ID_INSTANCE    e.g. 7103123456
  GREEN_API_TOKEN          the instance's apiTokenInstance
  WHATSAPP_GROUP_CHAT_ID   e.g. 120363012345678901@g.us, or instead:
  WHATSAPP_GROUP_NAME      the group's exact name; the ID is looked up for you
  GREEN_API_URL            optional; the apiUrl shown in your Green API console
                           (default https://api.green-api.com)
  SEND_AT_IST              optional; e.g. 09:00. Scheduled runs wait until then
  DRY_RUN                  optional; "1" prints the message instead of sending

Python 3.8+, standard library only.
"""

import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
HERE = Path(__file__).resolve().parent


def load(name):
    lines = (HERE / "messages" / name).read_text(encoding="utf-8").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.startswith("#")]


def pick(items, day):
    return items[day % len(items)]


def todays_message(today=None):
    today = today or datetime.now(IST).date()
    day = today.toordinal()
    line = pick(load("greetings.txt"), day)
    quote, _, author = pick(load("quotes.txt"), day).partition("|")
    author = author.strip() or "Unknown"
    closing = pick(load("closings.txt"), day)
    header = pick(load("headers.txt"), day)
    return (
        f"🌅 *{header}* 🌅\n\n"
        f"{line}\n\n"
        "💡 *Quote of the Day:*\n"
        f"_\"{quote.strip()}\"_ — {author}\n\n"
        f"{closing}"
    )


def is_timed_run():
    """True for the daily automatic run (GitHub schedule, or the outside alarm
    that calls "Run workflow" with timed=true). False when someone presses
    Run workflow by hand, which sends straight away."""
    return (os.environ.get("GITHUB_EVENT_NAME") == "schedule"
            or os.environ.get("TIMED_RUN", "").lower() == "true")


MARKER = HERE / "last_sent.txt"
LATEST_IST = os.environ.get("LATEST_IST", "11:00")


def already_sent_today():
    try:
        return MARKER.read_text().strip() == datetime.now(IST).date().isoformat()
    except FileNotFoundError:
        return False


def wait_until_send_time():
    """Timed (automatic) runs: skip if today's message already went out, wait
    until SEND_AT_IST if early, and give up after LATEST_IST. Manual runs send now."""
    if not is_timed_run():
        return True
    if already_sent_today():
        print("Today's message was already sent. Nothing to do.")
        return False
    target = os.environ.get("SEND_AT_IST", "").strip() or "09:00"
    now = datetime.now(IST)

    def at(hhmm):
        hh, mm = (int(x) for x in hhmm.split(":"))
        return now.replace(hour=hh, minute=mm, second=0, microsecond=0)

    if now > at(LATEST_IST):
        print(f"Too late (after {LATEST_IST} IST); skipping today.")
        return False
    wait = (at(target) - now).total_seconds()
    if wait > 0:
        print(f"Waiting {int(wait)}s until {target} IST...", flush=True)
        time.sleep(wait)
    return True


def mark_sent():
    MARKER.write_text(datetime.now(IST).date().isoformat() + "\n")


def api(method, payload=None):
    api_url = (os.environ.get("GREEN_API_URL") or "https://api.green-api.com").strip().rstrip("/")
    id_instance = os.environ["GREEN_API_ID_INSTANCE"].strip()
    token = os.environ["GREEN_API_TOKEN"].strip()
    url = f"{api_url}/waInstance{id_instance}/{method}/{token}"
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"},
        method="GET" if data is None else "POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def group_chat_id():
    chat_id = (os.environ.get("WHATSAPP_GROUP_CHAT_ID") or "").strip()
    if chat_id:
        return chat_id
    name = (os.environ.get("WHATSAPP_GROUP_NAME") or "").strip()
    if not name:
        sys.exit("Set WHATSAPP_GROUP_CHAT_ID or WHATSAPP_GROUP_NAME as a GitHub Secret.")
    groups = [c for c in api("getChats") if str(c.get("id", "")).endswith("@g.us")]
    for c in groups:
        if str(c.get("name", "")).strip().lower() == name.lower():
            print("Group found:", c["id"])
            return c["id"]
    print("Your groups:")
    for c in groups:
        print(f"  {c['id']}    {c.get('name', '(no name)')}")
    sys.exit(f"No group named {name!r}. Check the name, or set WHATSAPP_GROUP_CHAT_ID from the list above.")


def send(message):
    print("Sent:", api("sendMessage", {"chatId": group_chat_id(), "message": message}))


def main():
    message = todays_message()
    print(message)
    print("-" * 40)
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN=1, not sending.")
        return
    try:
        if wait_until_send_time():
            send(message)
            mark_sent()
    except KeyError as e:
        sys.exit(f"Missing setting: {e}. Add it as a GitHub Secret.")
    except urllib.error.HTTPError as e:
        sys.exit(f"Green API error {e.code}: {e.read().decode('utf-8', 'replace')}")


if __name__ == "__main__":
    main()
