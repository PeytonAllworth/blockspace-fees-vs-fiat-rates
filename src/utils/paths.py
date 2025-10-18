"""Path management for data and output files."""

from pathlib import Path

# Project root
ROOT = Path(__file__).parent.parent.parent

# Data directories
DATA = ROOT / "data"
RAW = DATA / "raw"
CACHE = DATA / "cache"
SEED = DATA / "seed"
PROCESSED = DATA / "processed"

# Output directories
FIGURES = ROOT / "figures"
OUT = ROOT / "out"
CSV = OUT / "csv"

# Ensure all directories exist
for directory in [RAW, CACHE, SEED, PROCESSED, FIGURES, CSV]:
    directory.mkdir(parents=True, exist_ok=True)


def get_raw_path(filename: str) -> Path:
    """Get path for raw data file."""
    return RAW / filename


def get_cache_path(filename: str) -> Path:
    """Get path for cached data file."""
    return CACHE / filename


def get_seed_path(filename: str) -> Path:
    """Get path for seed data file."""
    return SEED / filename


def get_processed_path(filename: str) -> Path:
    """Get path for processed data file."""
    return PROCESSED / filename


def get_chart_path(filename: str) -> Path:
    """Get path for chart file."""
    return FIGURES / filename


def get_csv_path(filename: str) -> Path:
    """Get path for CSV export."""
    return CSV / filename

