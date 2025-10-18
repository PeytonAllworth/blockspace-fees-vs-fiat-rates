"""Fiat macro rate data ingestion (EFFR, SOFR, Treasury yields)."""

import logging
from datetime import datetime
from typing import Dict
import pandas as pd

from config import MACRO_SOURCES
from ..utils.fetch import fetch_with_fallback

logger = logging.getLogger(__name__)


def fetch_macro_data() -> tuple[pd.DataFrame, Dict[str, str]]:
    """
    Fetch fiat macro rate data from live APIs with cache fallback.
    
    Returns:
        Tuple of (dataframe, provenance_dict)
        DataFrame has columns: date (index), effr, sofr, ust2y, ust10y (all in %)
        provenance_dict maps data source to "live"/"cache"
    """
    logger.info("\n" + "="*60)
    logger.info("FETCHING MACRO DATA")
    logger.info("="*60)
    
    provenance = {}
    
    # Fetch EFFR (Effective Federal Funds Rate) from NY Fed
    try:
        url = MACRO_SOURCES['effr']
        path, prov = fetch_with_fallback(
            url,
            f"nyfed_rates_{datetime.now().strftime('%Y%m%d')}.csv",
            "nyfed_rates.csv"
        )
        provenance['effr'] = prov
        
        df = pd.read_csv(path)
        
        # NY Fed API returns all rate types in one CSV - filter for EFFR
        effr_df = df[df['Rate Type'] == 'EFFR'].copy()
        effr_df = effr_df[['Effective Date', 'Rate (%)']].copy()
        effr_df.columns = ['date', 'effr']
        
        effr_df['date'] = pd.to_datetime(effr_df['date'], utc=True)
        effr_df['effr'] = pd.to_numeric(effr_df['effr'], errors='coerce')
        effr_df = effr_df.dropna(subset=['effr'])
        effr_df = effr_df.set_index('date').sort_index()
        
        logger.info(f"✓ EFFR data: {len(effr_df)} records ({prov})")
    except Exception as e:
        logger.error(f"Failed to fetch EFFR: {e}")
        raise RuntimeError(f"Unable to fetch EFFR data from NY Fed API: {e}")
    
    # Fetch SOFR (Secured Overnight Financing Rate) from NY Fed
    # Note: The same API endpoint returns both EFFR and SOFR, but we'll fetch again to maintain the fallback pattern
    try:
        url = MACRO_SOURCES['sofr']
        path, prov = fetch_with_fallback(
            url,
            f"nyfed_rates_{datetime.now().strftime('%Y%m%d')}.csv",
            "nyfed_rates.csv"
        )
        provenance['sofr'] = prov
        
        df = pd.read_csv(path)
        
        # NY Fed API returns all rate types in one CSV - filter for SOFR
        sofr_df = df[df['Rate Type'] == 'SOFR'].copy()
        if not sofr_df.empty:
            sofr_df = sofr_df[['Effective Date', 'Rate (%)']].copy()
            sofr_df.columns = ['date', 'sofr']
            
            sofr_df['date'] = pd.to_datetime(sofr_df['date'], utc=True)
            sofr_df['sofr'] = pd.to_numeric(sofr_df['sofr'], errors='coerce')
            sofr_df = sofr_df.dropna(subset=['sofr'])
            sofr_df = sofr_df.set_index('date').sort_index()
        else:
            logger.warning("No SOFR data found in response")
            sofr_df = pd.DataFrame(columns=['sofr'])
        
        logger.info(f"✓ SOFR data: {len(sofr_df)} records ({prov})")
    except Exception as e:
        logger.error(f"Failed to fetch SOFR: {e}")
        raise RuntimeError(f"Unable to fetch SOFR data from NY Fed API: {e}")
    
    # Fetch 2-Year Treasury yields from FRED
    try:
        url = MACRO_SOURCES['treasury_2y']
        path, prov = fetch_with_fallback(
            url,
            f"fred_dgs2_{datetime.now().strftime('%Y%m%d')}.csv",
            "fred_dgs2.csv"
        )
        provenance['treasury_2y'] = prov
        
        ust2y_df = pd.read_csv(path)
        ust2y_df.columns = ['date', 'ust2y']
        ust2y_df['date'] = pd.to_datetime(ust2y_df['date'], utc=True)
        ust2y_df['ust2y'] = pd.to_numeric(ust2y_df['ust2y'], errors='coerce')
        ust2y_df = ust2y_df.set_index('date').sort_index()
        
        logger.info(f"✓ 2Y Treasury data: {len(ust2y_df)} records ({prov})")
    except Exception as e:
        logger.error(f"Failed to fetch 2Y Treasury yields: {e}")
        raise RuntimeError(f"Unable to fetch 2Y Treasury data from FRED API: {e}")
    
    # Fetch 10-Year Treasury yields from FRED
    try:
        url = MACRO_SOURCES['treasury_10y']
        path, prov = fetch_with_fallback(
            url,
            f"fred_dgs10_{datetime.now().strftime('%Y%m%d')}.csv",
            "fred_dgs10.csv"
        )
        provenance['treasury_10y'] = prov
        
        ust10y_df = pd.read_csv(path)
        ust10y_df.columns = ['date', 'ust10y']
        ust10y_df['date'] = pd.to_datetime(ust10y_df['date'], utc=True)
        ust10y_df['ust10y'] = pd.to_numeric(ust10y_df['ust10y'], errors='coerce')
        ust10y_df = ust10y_df.set_index('date').sort_index()
        
        logger.info(f"✓ 10Y Treasury data: {len(ust10y_df)} records ({prov})")
    except Exception as e:
        logger.error(f"Failed to fetch 10Y Treasury yields: {e}")
        raise RuntimeError(f"Unable to fetch 10Y Treasury data from FRED API: {e}")
    
    # Merge all macro data
    merged = effr_df.join(sofr_df, how='outer')
    merged = merged.join(ust2y_df, how='outer')
    merged = merged.join(ust10y_df, how='outer')
    
    logger.info(f"\n✓ Macro data: {len(merged)} days from {merged.index.min().date()} to {merged.index.max().date()}")
    
    return merged, provenance

