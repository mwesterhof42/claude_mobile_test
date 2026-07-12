# 🎂 Birthday Text Spammer

A little Python script that sends **50 happy-birthday texts at random times
throughout the day** via [Twilio](https://www.twilio.com/) — perfect for a
friend's big 5-0.

## How it works

The script builds a randomized schedule of send times between a start and end
time (default 08:00–22:00), then sleeps until each one and sends the next
birthday message. There are 50 hand-written messages so no two in a row feel
identical.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get Twilio credentials** (free trial works fine for 50 texts):
   - Sign up at https://www.twilio.com/try-twilio
   - Grab your **Account SID** and **Auth Token** from the console
   - Get a Twilio phone number to send from
   - Note: on a trial account you must first verify the recipient's number

3. **Configure:**
   ```bash
   cp .env.example .env
   # edit .env with your real values
   set -a && source .env && set +a
   ```

## Usage

**Preview the schedule without sending anything** (do this first!):
```bash
python birthday_texts.py --dry-run
```

**Send for real** — leave it running all day (use `nohup`/`tmux` if needed):
```bash
python birthday_texts.py
```

**Customize count and time window:**
```bash
python birthday_texts.py --count 50 --start 09:00 --end 21:00
```

## Options

| Flag        | Default | Description                              |
|-------------|---------|------------------------------------------|
| `--count`   | `50`    | Number of texts to send                  |
| `--start`   | `08:00` | Window start (HH:MM)                     |
| `--end`     | `22:00` | Window end (HH:MM)                       |
| `--dry-run` | off     | Print the schedule/messages, send nothing |

## Notes

- Times that have already passed (if you start mid-day) are skipped so you
  don't get a burst of overdue texts at once.
- Standard Twilio SMS rates apply. 50 texts is well within free trial credit.
- Be kind — make sure it's a good-natured friend who'll enjoy the barrage. 😄
