"""Configuration for Bitcoin Liquidity Economics study."""

from datetime import datetime

# =========================
# STUDY PARAMETERS
# =========================

# Rolling correlation windows (days)
ROLLING_WINDOWS = [30, 90, 180, 365]

# Lag correlation range (±N days)
MAX_LAG = 180

# Use logarithmic scale for fee charts
LOG_FEES = True

# Annotate Bitcoin events on charts
ANNOTATE_EVENTS = True

# =========================
# BITCOIN EVENTS
# =========================

BITCOIN_EVENTS = {
    '2012-11-28': 'Halving 1',
    '2016-07-09': 'Halving 2',
    '2020-05-11': 'Halving 3',
    '2021-11-14': 'Taproot',
    '2024-01-10': 'Spot ETF',
    '2024-04-20': 'Halving 4',
}

# FOMC meetings (optional - empty for now)
FOMC_MEETINGS = {}

# =========================
# DATA SOURCE URLs (REAL APIS ONLY)
# =========================

# Bitcoin Layer 1 Blockspace Fee Data
# Source: Blockchain.info public API (no auth required)
# Data range: 2009-present
BITCOIN_SOURCES = {
    # Average fee per transaction in USD - represents cost to use Bitcoin blockspace
    # Using market-price endpoint to get BTC price data
    'avg_fee_usd': 'https://api.blockchain.info/charts/transaction-fees-usd?timespan=all&format=json',
    
    # Bitcoin spot price (USD) from Blockchain.info
    # Using their market price endpoint which is more reliable
    'btc_price': 'https://api.blockchain.info/charts/market-price?timespan=all&format=json',
}

# Federal Reserve & US Treasury Interest Rates
# These are the official government APIs for policy rates
MACRO_SOURCES = {
    # EFFR: Effective Federal Funds Rate (overnight policy rate)
    # Source: Federal Reserve Bank of New York (official)
    # Data range: 2000-present
    'effr': 'https://markets.newyorkfed.org/api/rates/all/search.csv?startDate=2000-01-01&type=rate&productCode=EFFR',
    
    # SOFR: Secured Overnight Financing Rate (replaced LIBOR)
    # Source: Federal Reserve Bank of New York (official)
    # Data range: 2018-present
    'sofr': 'https://markets.newyorkfed.org/api/rates/all/search.csv?startDate=2018-01-01&type=rate&productCode=SOFR',
    
    # US Treasury Yield Curve (2Y, 10Y)
    # Source: FRED (Federal Reserve Economic Data) - St. Louis Fed
    # Using separate series for 2-Year and 10-Year Treasury yields
    # Data range: 1976-present
    'treasury_2y': 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2',
    'treasury_10y': 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10',
}

# =========================
# FETCH SETTINGS
# =========================

# HTTP retry configuration
RETRY_COUNT = 3
RETRY_BACKOFF = 0.5
REQUEST_TIMEOUT = 30

# Cache expiry (days) - refresh if older
CACHE_EXPIRY_DAYS = 1

# =========================
# OUTPUT SETTINGS
# =========================

# Chart format
CHART_DPI = 300
CHART_FIGSIZE = (14, 6)

# Report generation
GENERATE_REPORT = True

