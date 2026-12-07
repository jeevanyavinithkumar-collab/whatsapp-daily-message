#!/usr/bin/env python3
"""Send one daily message to a WhatsApp group through Green API.

Alternates by day: even days send a motivation message, odd days a sales tip.
Messages come from messages/motivation.txt and messages/sales_tips.txt
(one message per line). Each list is walked in order, so nothing repeats
until a whole list has been used.

Settings come from environment variables (GitHub Secrets), never the code:
  GREEN_API_ID_INSTANCE    e.g. 7103123456
  GREEN_API_TOKEN          the instance's apiTokenInstance
  WHATSAPP_GROUP_CHAT_ID   e.g. 120363012345678901@g.us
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


def send(message):
    api_url = (os.environ.get("GREEN_API_URL") or "https://api.green-api.com").strip().rstrip("/")
    id_instance = os.environ["GREEN_API_ID_INSTANCE"].strip()
    token = os.environ["GREEN_API_TOKEN"].strip()
    chat_id = os.environ["WHATSAPP_GROUP_CHAT_ID"].strip()

    url = f"{api_url}/waInstance{id_instance}/sendMessage/{token}"
    body = json.dumps({"chatId": chat_id, "message": message}).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print("Sent:", resp.read().decode("utf-8"))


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
