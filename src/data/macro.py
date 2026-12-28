"""Load the original reference-rate observations distributed by FRED."""

from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from config import MACRO_SOURCES, MACRO_SERIES
from ..utils.fetch import fetch_with_fallback


def parse_fred(path: Path, column: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    date_col = next((c for c in ("observation_date", "DATE", "date") if c in df), None)
    series = MACRO_SERIES[column]
    if date_col is None or series not in df:
        raise ValueError(f"Unexpected FRED columns for {series}")
    index = pd.DatetimeIndex(pd.to_datetime(df[date_col], utc=True, errors="raise"), name="date")
    if index.has_duplicates:
        raise ValueError(f"Duplicate observation dates for {series}")
    result = pd.DataFrame({column: pd.to_numeric(df[series], errors="coerce").to_numpy()}, index=index)
    if not result[column].notna().any():
        raise ValueError(f"No valid observations for {series}")
    return result.sort_index()


def fetch_macro_data() -> tuple[pd.DataFrame, dict[str, str]]:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    frames, provenance = [], {}
    for column, url in MACRO_SOURCES.items():
        path, status = fetch_with_fallback(url, f"fred_{column}_{stamp}.csv", f"fred_{column}.csv")
        frames.append(parse_fred(path, column))
        provenance[column] = status
    return pd.concat(frames, axis=1).sort_index(), provenance
