"""Bitcoin blockspace fee and price data ingestion."""

import json
import logging
from datetime import datetime
from typing import Dict
import pandas as pd

from config import BITCOIN_SOURCES
from ..utils.fetch import fetch_with_fallback

logger = logging.getLogger(__name__)


def fetch_bitcoin_data() -> tuple[pd.DataFrame, Dict[str, str]]:
    """
    Fetch Bitcoin fee and price data from live APIs with cache fallback.
    
    Returns:
        Tuple of (dataframe, provenance_dict)
        DataFrame has columns: date (index), avg_fee_usd, btc_price_usd
        provenance_dict maps data source to "live"/"cache"
    """
    logger.info("\n" + "="*60)
    logger.info("FETCHING BITCOIN DATA")
    logger.info("="*60)
    
    provenance = {}
    
    # Fetch average transaction fee in USD from Blockchain.info API
    try:
        url = BITCOIN_SOURCES['avg_fee_usd']
        path, prov = fetch_with_fallback(
            url,
            f"blockchain_avg_fee_usd_{datetime.now().strftime('%Y%m%d')}.json",
            "blockchain_avg_fee_usd.json"
        )
        provenance['avg_fee_usd'] = prov
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        records = []
        for point in data.get('values', []):
            if point and point.get('y') is not None:
                records.append({
                    'date': pd.to_datetime(point['x'], unit='s', utc=True),
                    'avg_fee_usd': float(point['y'])
                })
        
        if not records:
            raise ValueError("API returned empty data")
        
        fee_df = pd.DataFrame(records)
        fee_df['date'] = pd.to_datetime(fee_df['date'], utc=True)
        fee_df = fee_df.set_index('date').sort_index()
        
        logger.info(f"✓ Fee data: {len(fee_df)} records ({prov})")
    except Exception as e:
        logger.error(f"Failed to fetch fee data: {e}")
        raise RuntimeError(f"Unable to fetch Bitcoin fee data from API: {e}")
    
    # Fetch BTC price from Blockchain.info API
    try:
        url = BITCOIN_SOURCES['btc_price']
        path, prov = fetch_with_fallback(
            url,
            f"blockchain_market_price_{datetime.now().strftime('%Y%m%d')}.json",
            "blockchain_market_price.json"
        )
        provenance['btc_price'] = prov
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        records = []
        for point in data.get('values', []):
            if point and point.get('y') is not None:
                records.append({
                    'date': pd.to_datetime(point['x'], unit='s', utc=True),
                    'btc_price_usd': float(point['y'])
                })
        
        if not records:
            raise ValueError("API returned empty data")
        
        price_df = pd.DataFrame(records)
        price_df['date'] = pd.to_datetime(price_df['date'], utc=True)
        price_df = price_df.set_index('date').sort_index()
        
        logger.info(f"✓ Price data: {len(price_df)} records ({prov})")
    except Exception as e:
        logger.error(f"Failed to fetch price data: {e}")
        raise RuntimeError(f"Unable to fetch Bitcoin price data from API: {e}")
    
    # Merge
    merged = fee_df.join(price_df, how='outer')
    
    logger.info(f"\n✓ Bitcoin data: {len(merged)} days from {merged.index.min().date()} to {merged.index.max().date()}")
    
    return merged, provenance

