#!/usr/bin/env python3
"""List your WhatsApp groups and their chat IDs via Green API getChats.

Run on your own computer once, after scanning the QR code:
  GREEN_API_ID_INSTANCE=... GREEN_API_TOKEN=... python3 find_group_id.py
(Add GREEN_API_URL=... if your console shows an apiUrl other than api.green-api.com.)
"""

import json
import os
import urllib.request

api_url = (os.environ.get("GREEN_API_URL") or "https://api.green-api.com").strip().rstrip("/")
url = f"{api_url}/waInstance{os.environ['GREEN_API_ID_INSTANCE'].strip()}/getChats/{os.environ['GREEN_API_TOKEN'].strip()}"

with urllib.request.urlopen(url, timeout=60) as resp:
    chats = json.load(resp)

groups = [c for c in chats if str(c.get("id", "")).endswith("@g.us")]
if not groups:
    print("No groups found. Send any message in the group from your phone, then try again.")
for c in groups:
    print(f"{c['id']}    {c.get('name', '(no name)')}")
