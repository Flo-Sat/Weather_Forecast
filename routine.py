"""Recurring extract: fetch new data since the last stored timestamp and append it to the monthly pickles."""
import os
import schedule
import time
from datetime import datetime, timedelta, timezone
from dotenv import dotenv_values
import Requests_functions
import storage

# "weekly" or "daily": change here (or via the FREQUENCY env variable) to switch the routine frequency.
FREQUENCY = os.environ.get("FREQUENCY", "weekly")
RUN_AT = os.environ.get("RUN_AT", "12:00")
CHUNK = timedelta(days=7)  # max size of one API request when catching up

PERIODS = {
    "weekly": (timedelta(days=7), lambda: schedule.every().wednesday),
    "daily": (timedelta(days=1), lambda: schedule.every().day),
}

# Environment variables (Docker) take precedence over the local .env file.
config = {**dotenv_values(".env"), **os.environ}


def task():
    lookback, _ = PERIODS[FREQUENCY]
    end = datetime.now(timezone.utc)
    last = storage.last_timestamp()
    # Resume from the last stored point; if nothing is stored yet, fetch the usual period.
    start = last if last else end - lookback
    if start < end - lookback:
        print(f"Catching up missing data since {start:%Y-%m-%d %H:%M} UTC", flush=True)

    total = 0
    for chunk_start, chunk_end in Requests_functions.ranges(start, end, CHUNK):
        df = Requests_functions.fetch_station_range(config, chunk_start, chunk_end)
        storage.save_monthly(df)
        total += len(df)
    print(f"[{end:%Y-%m-%d %H:%M} UTC] {total} rows saved ({start:%Y-%m-%d %H:%M} -> {end:%Y-%m-%d %H:%M})", flush=True)


if __name__ == "__main__":
    task()  # run once at startup so that a restart immediately fills any gap
    _, every = PERIODS[FREQUENCY]
    every().at(RUN_AT).do(task)
    print(f"Scheduled {FREQUENCY} at {RUN_AT}", flush=True)
    while True:
        schedule.run_pending()
        time.sleep(60)
