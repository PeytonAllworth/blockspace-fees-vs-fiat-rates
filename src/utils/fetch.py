"""Fetch a real data source, with explicitly labeled cached fallback."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import logging
import time
from urllib.request import Request, urlopen
from config import RETRY_COUNT, RETRY_BACKOFF, REQUEST_TIMEOUT, CACHE_EXPIRY_DAYS
from .paths import get_raw_path, get_cache_path

logger = logging.getLogger(__name__)


def fetch_with_fallback(url: str, raw_filename: str, cache_filename: str) -> tuple[Path, str]:
    raw, cache = get_raw_path(raw_filename), get_cache_path(cache_filename)
    last_error = None
    for attempt in range(RETRY_COUNT + 1):
        try:
            request = Request(url, headers={"User-Agent": "BitcoinFeeResearch/1.0"})
            with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                data = response.read()
            if not data:
                raise ValueError("Empty response")
            raw.write_bytes(data)
            cache.write_bytes(data)
            return raw, "live"
        except (OSError, ValueError) as exc:
            last_error = exc
            if attempt < RETRY_COUNT:
                time.sleep(RETRY_BACKOFF * (2 ** attempt))
    if cache.exists():
        age = datetime.now(timezone.utc) - datetime.fromtimestamp(cache.stat().st_mtime, timezone.utc)
        status = "cache" if age < timedelta(days=CACHE_EXPIRY_DAYS) else "stale_cache"
        logger.warning("Fetching %s failed; using %s (%s)", url, status, last_error)
        return cache, status
    raise RuntimeError(f"No live or cached data available for {url}") from last_error
