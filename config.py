"""Configuration for the exploratory weekly fee revenue study."""

ROLLING_WINDOWS = [13, 26, 52]
MAX_LAG = 12  # calendar weeks; descriptive, not causal
MIN_REGRESSION_WEEKS = 40
HAC_LAGS = 4

# Ask for unsampled daily data. The parser rejects irregular intraday/duplicate
# dates; missing days remain missing. Provider availability must be checked.
BITCOIN_SOURCES = {
    "total_fees_btc": "https://api.blockchain.info/charts/transaction-fees?timespan=all&sampled=false&format=json",
    "btc_price_usd": "https://api.blockchain.info/charts/market-price?timespan=all&sampled=false&format=json",
}

# FRED distributes EFFR and SOFR (NY Fed) and Treasury yields (Federal Reserve).
MACRO_SOURCES = {
    "effr": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=EFFR",
    "sofr": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=SOFR",
    "ust2y": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2",
    "ust10y": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10",
}
MACRO_SERIES = {"effr": "EFFR", "sofr": "SOFR", "ust2y": "DGS2", "ust10y": "DGS10"}
RETRY_COUNT = 3
RETRY_BACKOFF = 0.5
REQUEST_TIMEOUT = 30
CACHE_EXPIRY_DAYS = 1
CHART_DPI = 160
CHART_FIGSIZE = (11, 6)

BITCOIN_EVENTS = {
    "2012-11-28": "Halving 1", "2016-07-09": "Halving 2",
    "2020-05-11": "Halving 3", "2021-11-14": "Taproot",
    "2024-01-10": "US spot Bitcoin ETP approval", "2024-04-20": "Halving 4",
}
FOMC_MEETINGS = {}
