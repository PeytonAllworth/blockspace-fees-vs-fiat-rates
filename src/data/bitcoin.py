"""Daily on-chain fee revenue and BTC/USD price; not transaction fee rates."""

import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from config import BITCOIN_SOURCES
from ..utils.fetch import fetch_with_fallback


def parse_chart(path: Path, column: str) -> pd.DataFrame:
    payload = json.loads(path.read_text())
    if not isinstance(payload.get("values"), list) or not payload["values"]:
        raise ValueError(f"Missing observations for {column}")
    if payload.get("sampled") is True:
        raise ValueError(f"Provider returned sampled data for {column}")
    df = pd.DataFrame(payload["values"])
    timestamp = pd.to_datetime(df["x"], unit="s", utc=True, errors="raise")
    dates = timestamp.dt.normalize()
    if dates.duplicated().any():
        raise ValueError(f"Duplicate UTC dates for {column}; expected daily observations")
    values = pd.to_numeric(df["y"], errors="coerce")
    invalid = values.notna() & (~np.isfinite(values) | (values < 0))
    if invalid.any() or (column == "btc_price_usd" and (values == 0).any()):
        raise ValueError(f"Invalid values for {column}")
    result = pd.DataFrame({column: values.to_numpy()}, index=pd.DatetimeIndex(dates, name="date"))
    # Today's observation may represent an incomplete UTC day.
    result = result.loc[result.index < pd.Timestamp.now(tz="UTC").normalize()].sort_index()
    if not result[column].notna().any():
        raise ValueError(f"No completed observations for {column}")
    return result


def fetch_bitcoin_data() -> tuple[pd.DataFrame, dict[str, str]]:
    provenance, frames = {}, []
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    for column, url in BITCOIN_SOURCES.items():
        path, status = fetch_with_fallback(url, f"{column}_{stamp}.json", f"{column}.json")
        frames.append(parse_chart(path, column))
        provenance[column] = status
    return frames[0].join(frames[1], how="outer"), provenance
