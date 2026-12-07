# Daily WhatsApp group message (Green API + GitHub Actions)

Sends one message a day to a WhatsApp group at **9:00 AM IST**, alternating between a
motivation message and a sales tip. There are 60 of each, walked in order, so nothing
repeats for about 4 months. Free to run: GitHub Actions is the scheduler, and the
Green API free "Developer" plan covers one message a day (check their current limits).

## Files

| File | What it does |
|---|---|
| `send_daily.py` | Picks today's message and sends it through Green API `sendMessage` |
| `messages/motivation.txt`, `messages/sales_tips.txt` | The message lists, one per line. Edit freely |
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

- **Time:** edit the `cron:` line in `.github/workflows/daily-message.yml`. It's in UTC, so
  subtract 5h30m from IST. 7:00 AM IST is `30 1 * * *`, 6:00 PM IST is `30 12 * * *`.
- **Messages:** edit the two `.txt` files. One message per line; `*bold*` and emojis work.
- **Try locally without sending:** `DRY_RUN=1 python3 send_daily.py`

## Good to know

- **Ban risk.** Green API is an unofficial WhatsApp gateway. WhatsApp can restrict or ban
  numbers that use one, especially for bulk or spammy sending. One message a day to a
  group you're in is low risk, but use a number you can afford to lose if possible, not
  your main business number.
- **Timing.** GitHub's scheduled runs can start 5 to 15 minutes late at busy times.
- **Inactivity.** GitHub pauses scheduled workflows in a repo with no commits for 60 days
  (it emails you first). Any small commit, or clicking "Enable workflow", restarts it.
- **Phone.** The linked phone doesn't need to stay online, but if WhatsApp logs out the
  linked device, scan the QR code again.
