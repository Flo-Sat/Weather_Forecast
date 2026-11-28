"""Monthly pickle storage: one file per month in DATA_DIR, named YYYY-MM.pkl."""
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")


def month_path(period):
    return DATA_DIR / f"{period}.pkl"


def save_monthly(df):
    """Split df by month and merge each part into its monthly pickle.

    Existing rows are kept; rows already present (same timestamp) are
    replaced by the new values, so re-running an extract is safe.
    """
    if df.empty:
        return []
    df = df.copy()
    df.index = pd.to_datetime(df.index, utc=True)
    DATA_DIR.mkdir(exist_ok=True)

    written = []
    months = df.index.strftime("%Y-%m")  # month in UTC
    for period, part in df.groupby(months):
        path = month_path(period)
        if path.exists():
            part = pd.concat([pd.read_pickle(path), part])
        part = part[~part.index.duplicated(keep="last")].sort_index()
        part.to_pickle(path)
        written.append(path)
    return written


def last_timestamp():
    """Most recent timestamp stored (UTC), or None if no data yet."""
    files = sorted(DATA_DIR.glob("*.pkl"))
    for path in reversed(files):  # skip empty files, if any
        df = pd.read_pickle(path)
        if not df.empty:
            return df.index.max().to_pydatetime()
    return None


def load_months(start=None, end=None):
    """Load and concatenate monthly pickles, optionally limited to 'YYYY-MM' bounds."""
    files = sorted(DATA_DIR.glob("*.pkl"))
    if start:
        files = [f for f in files if f.stem >= start]
    if end:
        files = [f for f in files if f.stem <= end]
    if not files:
        return pd.DataFrame()
    return pd.concat(pd.read_pickle(f) for f in files).sort_index()
