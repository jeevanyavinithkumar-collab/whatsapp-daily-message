# Daily WhatsApp group message (Green API + GitHub Actions)

Sends a "Good Morning Team" message to a WhatsApp group every day at **9:00 AM IST**:
a motivating line, a Quote of the Day with its author, and a closing line. Quotes
don't repeat for 60 days. Free to run: GitHub Actions is the scheduler, and the
Green API free "Developer" plan covers one message a day (check their current limits).

## Files

| File | What it does |
|---|---|
| `send_daily.py` | Picks today's message and sends it through Green API `sendMessage` |
| `messages/greetings.txt`, `quotes.txt`, `closings.txt` | The message parts, one per line. Edit freely |
| `.github/workflows/daily-message.yml` | Runs the script every day at 03:30 UTC (9:00 AM IST) |
| `find_group_id.py` | One-off helper that prints your groups' chat IDs |

## Setup (about 15 minutes)

1. **Create a Green API instance.** Sign up at https://console.green-api.com, then create
   an instance (the free Developer plan is fine to start).
2. **Link WhatsApp.** In the instance page, open the QR code. On your phone go to
   WhatsApp → Settings → Linked devices → Link a device, and scan it. The instance should
   show as *authorized*.
3. **Copy three values** from the instance page: `idInstance`, `apiTokenInstance`, and
   `apiUrl` (for example `https://7103.api.greenapi.com`).
4. **(Optional) Find the group's chat ID** (ends in `@g.us`). You can skip this and use the group name instead. Either run:
   ```
   GREEN_API_ID_INSTANCE=... GREEN_API_TOKEN=... GREEN_API_URL=... python3 find_group_id.py
   ```
   or use the "getChats" method in the console's API tester and look for the group name.
   The WhatsApp number you linked must be a member of the group (and an admin, if the group
   only lets admins post).
5. **Put the code on GitHub.** Create a new **private** repository and upload this folder,
   keeping the `.github/workflows/` path as it is.
6. **Add the secrets** in the repo: Settings → Secrets and variables → Actions → New repository secret.

   | Secret name | Value |
   |---|---|
   | `GREEN_API_ID_INSTANCE` | your idInstance |
   | `GREEN_API_TOKEN` | your apiTokenInstance |
   | `WHATSAPP_GROUP_NAME` | the group's exact name (the ID is looked up for you) |
   | `WHATSAPP_GROUP_CHAT_ID` | optional instead of the name, e.g. `120363012345678901@g.us` |
   | `GREEN_API_URL` | your apiUrl (optional, defaults to `https://api.green-api.com`) |

7. **Test it now.** Actions tab → "Daily WhatsApp message" → **Run workflow**. The message
   should appear in the group within a minute. After that it runs by itself every day.

## Changing things

- **Time:** in `.github/workflows/daily-message.yml`, change `SEND_AT_IST` and `LATEST_IST`,
  and shift the `cron:` lines to match (they're in UTC: IST minus 5h30m).
- **Messages:** edit the `.txt` files in `messages/` (greetings, quotes as `quote | author`, closings). `sales_tips.txt` is kept but not used right now. One message per line; `*bold*` and emojis work.
- **Try locally without sending:** `DRY_RUN=1 python3 send_daily.py`

## Good to know

- **Ban risk.** Green API is an unofficial WhatsApp gateway. WhatsApp can restrict or ban
  numbers that use one, especially for bulk or spammy sending. One message a day to a
  group you're in is low risk, but use a number you can afford to lose if possible, not
  your main business number.
- **Timing.** GitHub's timer can start late or skip a run, so the workflow has 8 alarms
  between 8:15 and 10:30 AM IST. The first that runs waits until 9:00 and sends; it then
  saves the date in `last_sent.txt`, so later alarms do nothing. If every alarm before
  9:00 is delayed, the message goes out a little late (never after 11:00 AM IST).
- **Inactivity.** GitHub pauses scheduled workflows in a repo with no commits for 60 days
  (it emails you first). Any small commit, or clicking "Enable workflow", restarts it.
- **Phone.** The linked phone doesn't need to stay online, but if WhatsApp logs out the
  linked device, scan the QR code again.
