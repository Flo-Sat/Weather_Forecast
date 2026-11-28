"""Initial extract: pull all data between import_start and import_end into monthly pickles."""
import os
from datetime import datetime, timedelta, timezone
from dotenv import dotenv_values
import Requests_functions
import storage

import_start = "10/10/2025"
import_end = "10/11/2025"
CHUNK = timedelta(days=7)  # size of each API request


if __name__ == "__main__":
    config = {**dotenv_values(".env"), **os.environ}
    start = datetime.strptime(import_start, "%d/%m/%Y").replace(tzinfo=timezone.utc)
    end = datetime.strptime(import_end, "%d/%m/%Y").replace(tzinfo=timezone.utc)
    for chunk_start, chunk_end in Requests_functions.ranges(start, end, CHUNK):
        df = Requests_functions.fetch_station_range(config, chunk_start, chunk_end)
        written = storage.save_monthly(df)
        print(f"{chunk_start:%Y-%m-%d} -> {chunk_end:%Y-%m-%d}: {len(df)} rows, {[p.name for p in written]}")
