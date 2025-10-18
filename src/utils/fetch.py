"""HTTP fetching with retry, cache, and seed fallback."""

import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import RETRY_COUNT, RETRY_BACKOFF, REQUEST_TIMEOUT, CACHE_EXPIRY_DAYS
from .paths import get_raw_path, get_cache_path

logger = logging.getLogger(__name__)


def create_session() -> requests.Session:
    """Create requests session with retry logic."""
    session = requests.Session()
    retry_strategy = Retry(
        total=RETRY_COUNT,
        backoff_factor=RETRY_BACKOFF,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def is_cache_fresh(cache_path: Path) -> bool:
    """Check if cached file is fresh enough."""
    if not cache_path.exists():
        return False
    
    mtime = datetime.fromtimestamp(cache_path.stat().st_mtime)
    age = datetime.now() - mtime
    return age < timedelta(days=CACHE_EXPIRY_DAYS)


def fetch_with_fallback(
    url: str,
    raw_filename: str,
    cache_filename: str,
    seed_filename: Optional[str] = None
) -> tuple[Path, str]:
    """
    Fetch data with two-tier fallback: live → cache.
    
    Args:
        url: URL to fetch from
        raw_filename: Filename for raw snapshot
        cache_filename: Filename for cached copy
        seed_filename: Deprecated - no longer used
    
    Returns:
        Tuple of (path, provenance) where provenance is "live" or "cache"
    """
    raw_path = get_raw_path(raw_filename)
    cache_path = get_cache_path(cache_filename)
    
    # Try live fetch
    try:
        logger.info(f"Fetching: {url}")
        session = create_session()
        response = session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        
        # Save to raw and cache
        raw_path.write_bytes(response.content)
        cache_path.write_bytes(response.content)
        
        logger.info(f"✓ Live fetch: {raw_filename} ({len(response.content)} bytes)")
        return raw_path, "live"
    
    except Exception as e:
        logger.warning(f"Live fetch failed: {e}")
    
    # Try cache
    if is_cache_fresh(cache_path):
        logger.info(f"✓ Using cache: {cache_filename}")
        return cache_path, "cache"
    elif cache_path.exists():
        logger.warning(f"⚠ Cache stale: {cache_filename} (using anyway)")
        return cache_path, "cache"
    
    raise RuntimeError(f"No data available for {raw_filename} (live API fetch failed and no cache available)")

