#!/usr/bin/env python3
"""Send 50 happy-birthday texts at random times through the day via Twilio.

Reads configuration from environment variables (see .env.example):

    TWILIO_ACCOUNT_SID   Your Twilio account SID
    TWILIO_AUTH_TOKEN    Your Twilio auth token
    TWILIO_FROM_NUMBER   The Twilio phone number to send from (e.g. +15551234567)
    BIRTHDAY_TO_NUMBER   The recipient's phone number (e.g. +15559876543)

Usage:
    python birthday_texts.py --dry-run          # print the schedule, send nothing
    python birthday_texts.py                     # run for real (blocks all day)
    python birthday_texts.py --count 50 \\
        --start 08:00 --end 22:00                # customize count and window

The script builds a randomized schedule of send times between --start and
--end, then sleeps until each one and sends the next message. Leave it running
(or run it under nohup/tmux) for the whole day.
"""

import argparse
import os
import random
import sys
import time
from datetime import datetime, timedelta

# 50+ birthday messages. If --count exceeds the list length the messages wrap
# around, and a running count ("#7 of 50") is appended so none feel identical.
MESSAGES = [
    "Happy 50th birthday! Half a century of being awesome. 🎉",
    "HAPPY BIRTHDAY!! 50 looks good on you. 🥳",
    "Another text, another reminder that you're OLD now. Happy 50th! 😂",
    "Fifty years young today! Hope it's a great one. 🎂",
    "Ding! Just checking in to say happy birthday again. 🎈",
    "50! Nifty! Happy birthday you legend.",
    "Wishing you the happiest of 50th birthdays! 🎁",
    "Half a century! That's a lot of candles. 🔥🎂",
    "Happy birthday! Sending you 50 reasons to smile today.",
    "You're not 50, you're 18 with 32 years of experience. 😉",
    "Cheers to 50 trips around the sun! 🌞",
    "Happy birthday, old timer! Only kidding — you're timeless.",
    "Beep beep! Another birthday message coming through. 🎉",
    "50 years of being amazing. Happy birthday!",
    "Hope your day is as wonderful as you are. Happy 50th!",
    "Birthday text #whatever — happy 50th, you deserve every one!",
    "Congrats on leveling up to 50! Achievement unlocked. 🏆",
    "Happy birthday! May your coffee be strong and your day be easy.",
    "50 and fabulous! Have the best day. ✨",
    "Just a little birthday spam because you're worth it. 🎊",
    "Happy 50th! Here's to health, happiness, and cake.",
    "You made it to 50! That's genuinely impressive. 🎉",
    "Sending birthday vibes your way. Happy 50th!",
    "Another year wiser, another text from me. Happy birthday!",
    "50 is the new 40, which is the new 30. Happy birthday!",
    "Hope you're having a fantastic birthday so far! 🥳",
    "Happy birthday! Don't forget to make a wish. 🕯️",
    "Half a century of memories. Here's to many more! 🥂",
    "You + 50 = still the best. Happy birthday!",
    "Ping! Reminder that today is all about you. 🎂",
    "Happy 50th birthday! Go treat yourself today.",
    "Warmest wishes on your golden birthday. ✨🎉",
    "50 candles might set off the smoke alarm — happy birthday!",
    "Every birthday is a gift. Happy 50th to you!",
    "Still spamming — happy birthday, you wonderful human!",
    "Happy birthday! Fifty and thriving. 💪",
    "Hope today brings you all the joy you bring others. Happy 50th!",
    "Cheers to the big 5-0! 🎈🎈🎈",
    "Happy birthday! May the rest of your day be pure celebration.",
    "You're officially half a century awesome. 🎉",
    "Birthday reminder #infinity: you are loved. Happy 50th!",
    "50 years down, plenty more to go. Happy birthday!",
    "Sending one more text just to make you smile. Happy 50th! 😄",
    "Happy birthday! Eat the cake. All of it. 🍰",
    "Golden jubilee of YOU. Happy 50th birthday!",
    "Hope your phone is blowing up with love today. (Sorry, that's me.) 🎉",
    "Happy 50th! Here's to aging like fine wine. 🍷",
    "One more happy birthday for the road! 🎂",
    "50 looks fantastic on you. Enjoy every second today!",
    "Last one for now — HAPPY 50TH BIRTHDAY! 🎉🎂🥳",
]


def build_schedule(count, start_time, end_time, now=None):
    """Return a sorted list of datetime send-times randomly spread in the window.

    Times strictly in the past (relative to now) are dropped so a mid-day start
    doesn't fire a burst of overdue messages at once.
    """
    now = now or datetime.now()
    today = now.date()
    start_dt = datetime.combine(today, start_time)
    end_dt = datetime.combine(today, end_time)
    if end_dt <= start_dt:
        raise ValueError("--end must be later than --start")

    span_seconds = int((end_dt - start_dt).total_seconds())
    offsets = sorted(random.sample(range(span_seconds), min(count, span_seconds)))
    times = [start_dt + timedelta(seconds=o) for o in offsets]
    # keep only future times
    times = [t for t in times if t >= now]
    return times


def parse_hhmm(value):
    return datetime.strptime(value, "%H:%M").time()


def get_config():
    cfg = {
        "sid": os.environ.get("TWILIO_ACCOUNT_SID"),
        "token": os.environ.get("TWILIO_AUTH_TOKEN"),
        "from_number": os.environ.get("TWILIO_FROM_NUMBER"),
        "to_number": os.environ.get("BIRTHDAY_TO_NUMBER"),
    }
    return cfg


def send_sms(client, from_number, to_number, body):
    message = client.messages.create(body=body, from_=from_number, to=to_number)
    return message.sid


def main(argv=None):
    parser = argparse.ArgumentParser(description="Spam happy-birthday texts via Twilio.")
    parser.add_argument("--count", type=int, default=50, help="Number of texts to send (default 50).")
    parser.add_argument("--start", type=parse_hhmm, default="08:00", help="Window start HH:MM (default 08:00).")
    parser.add_argument("--end", type=parse_hhmm, default="22:00", help="Window end HH:MM (default 22:00).")
    parser.add_argument("--dry-run", action="store_true", help="Print the schedule and messages without sending.")
    args = parser.parse_args(argv)

    try:
        schedule = build_schedule(args.count, args.start, args.end)
    except ValueError as e:
        parser.error(str(e))

    if not schedule:
        print("No send times fall in the future within the given window. Nothing to do.")
        return 0

    print(f"Scheduled {len(schedule)} texts between "
          f"{schedule[0].strftime('%H:%M:%S')} and {schedule[-1].strftime('%H:%M:%S')}:")
    for i, when in enumerate(schedule):
        msg = MESSAGES[i % len(MESSAGES)]
        print(f"  {when.strftime('%H:%M:%S')}  #{i + 1} of {len(schedule)}  {msg}")

    if args.dry_run:
        print("\n[dry-run] No messages were sent.")
        return 0

    cfg = get_config()
    missing = [k for k, v in cfg.items() if not v]
    if missing:
        print(
            "\nMissing required environment variables: "
            + ", ".join(
                {
                    "sid": "TWILIO_ACCOUNT_SID",
                    "token": "TWILIO_AUTH_TOKEN",
                    "from_number": "TWILIO_FROM_NUMBER",
                    "to_number": "BIRTHDAY_TO_NUMBER",
                }[k]
                for k in missing
            ),
            file=sys.stderr,
        )
        print("See .env.example and set these before running for real.", file=sys.stderr)
        return 1

    try:
        from twilio.rest import Client
    except ImportError:
        print("The 'twilio' package is not installed. Run: pip install -r requirements.txt", file=sys.stderr)
        return 1

    client = Client(cfg["sid"], cfg["token"])

    print(f"\nSending to {cfg['to_number']} from {cfg['from_number']}. Leave this running...\n")
    for i, when in enumerate(schedule):
        delay = (when - datetime.now()).total_seconds()
        if delay > 0:
            time.sleep(delay)
        body = MESSAGES[i % len(MESSAGES)]
        try:
            sid = send_sms(client, cfg["from_number"], cfg["to_number"], body)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Sent #{i + 1}/{len(schedule)} (sid={sid}): {body}")
        except Exception as e:  # noqa: BLE001 - keep going even if one send fails
            print(f"[{datetime.now().strftime('%H:%M:%S')}] FAILED #{i + 1}/{len(schedule)}: {e}", file=sys.stderr)

    print("\nAll done. Happy birthday to them! 🎉")
    return 0


if __name__ == "__main__":
    sys.exit(main())
