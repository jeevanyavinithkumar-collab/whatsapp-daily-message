#!/usr/bin/env python3
"""Send one daily message to a WhatsApp group through Green API.

Alternates by day: even days send a motivation message, odd days a sales tip.
Messages come from messages/motivation.txt and messages/sales_tips.txt
(one message per line). Each list is walked in order, so nothing repeats
until a whole list has been used.

Settings come from environment variables (GitHub Secrets), never the code:
  GREEN_API_ID_INSTANCE    e.g. 7103123456
  GREEN_API_TOKEN          the instance's apiTokenInstance
  WHATSAPP_GROUP_CHAT_ID   e.g. 120363012345678901@g.us, or instead:
  WHATSAPP_GROUP_NAME      the group's exact name; the ID is looked up for you
  GREEN_API_URL            optional; the apiUrl shown in your Green API console
                           (default https://api.green-api.com)
  DRY_RUN                  optional; "1" prints the message instead of sending

Python 3.8+, standard library only.
"""

import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
HERE = Path(__file__).resolve().parent


def load(name):
    lines = (HERE / "messages" / name).read_text(encoding="utf-8").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.startswith("#")]


def todays_message(today=None):
    today = today or datetime.now(IST).date()
    day = today.toordinal()
    if day % 2 == 0:
        items, header = load("motivation.txt"), "🌅 *Daily Motivation*"
    else:
        items, header = load("sales_tips.txt"), "💼 *Sales Tip of the Day*"
    text = items[(day // 2) % len(items)]
    return f"{header}\n\n{text}"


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
        send(message)
    except KeyError as e:
        sys.exit(f"Missing setting: {e}. Add it as a GitHub Secret.")
    except urllib.error.HTTPError as e:
        sys.exit(f"Green API error {e.code}: {e.read().decode('utf-8', 'replace')}")


if __name__ == "__main__":
    main()
