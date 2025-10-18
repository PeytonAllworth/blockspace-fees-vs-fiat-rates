"""Data harmonization, feature engineering, and correlation analysis."""

import logging
from typing import Dict, List
import numpy as np
import pandas as pd
from scipy import stats

from config import ROLLING_WINDOWS, MAX_LAG

logger = logging.getLogger(__name__)


def merge_and_harmonize(bitcoin_df: pd.DataFrame, macro_df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge Bitcoin and macro data on daily frequency.
    
    Args:
        bitcoin_df: Bitcoin fee and price data
        macro_df: Macro rate data
    
    Returns:
        Merged DataFrame with daily frequency
    
    Note:
        - Forward-fills macro rates (weekends/holidays)
        - Does NOT forward-fill Bitcoin fees (gaps = no activity)
    """
    logger.info("\n" + "="*60)
    logger.info("HARMONIZING DATA")
    logger.info("="*60)
    
    # Outer join
    merged = bitcoin_df.join(macro_df, how='outer')
    merged = merged.sort_index()
    
    # Forward-fill macro rates (policy doesn't change on weekends)
    macro_cols = ['effr', 'sofr', 'ust2y', 'ust10y']
    for col in macro_cols:
        if col in merged.columns:
            merged[col] = merged[col].ffill()
    
    logger.info(f"✓ Merged: {len(merged)} days")
    return merged


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create derived features for analysis.
    
    Args:
        df: Merged DataFrame
    
    Returns:
        DataFrame with additional feature columns
    
    Features created:
        - fee_metric: Primary fee metric (avg_fee_usd - average transaction fee in USD)
        - fee_log: log1p of fee metric
        - fee_normalized: z-score of fees
        - effr_normalized: z-score of EFFR
        - policy_divergence_index: z(fee) - z(effr)
        - term_spread: ust10y - ust2y
        - sofr_spread: sofr - effr
    """
    logger.info("Engineering features...")
    df = df.copy()
    
    # Primary fee metric - use avg_fee_usd from blockchain.info
    if 'avg_fee_usd' in df.columns and df['avg_fee_usd'].notna().sum() > 100:
        df['fee_metric'] = df['avg_fee_usd']
        logger.info("Using avg_fee_usd as primary metric (average transaction fee in USD)")
    else:
        raise ValueError("No valid fee metric found - avg_fee_usd not available")
    
    # Log transform
    df['fee_log'] = np.log1p(df['fee_metric'])
    
    # Z-scores for normalized comparison
    fee_valid = df['fee_metric'].dropna()
    if len(fee_valid) > 0:
        df['fee_normalized'] = (df['fee_metric'] - fee_valid.mean()) / fee_valid.std()
    
    effr_valid = df['effr'].dropna()
    if len(effr_valid) > 0:
        df['effr_normalized'] = (df['effr'] - effr_valid.mean()) / effr_valid.std()
    
    # Policy Divergence Index
    if 'fee_normalized' in df.columns and 'effr_normalized' in df.columns:
        df['policy_divergence_index'] = df['fee_normalized'] - df['effr_normalized']
    
    # Macro spreads
    if 'ust10y' in df.columns and 'ust2y' in df.columns:
        df['term_spread'] = df['ust10y'] - df['ust2y']
    
    if 'sofr' in df.columns and 'effr' in df.columns:
        df['sofr_spread'] = df['sofr'] - df['effr']
    
    logger.info(f"✓ Features: {list(df.columns)}")
    return df


def compute_rolling_correlations(df: pd.DataFrame) -> Dict[int, pd.DataFrame]:
    """
    Compute rolling Pearson correlations between fee metric and macro rates.
    
    Args:
        df: DataFrame with fee_metric and macro columns
    
    Returns:
        Dictionary mapping window size to correlation DataFrame
    """
    logger.info(f"Computing rolling correlations for windows: {ROLLING_WINDOWS}")
    
    results = {}
    macro_cols = ['effr', 'sofr', 'ust2y', 'ust10y']
    available = [col for col in macro_cols if col in df.columns]
    
    if 'fee_metric' not in df.columns:
        raise ValueError("fee_metric not found")
    
    for window in ROLLING_WINDOWS:
        corr_df = pd.DataFrame(index=df.index)
        
        for macro_col in available:
            col_name = f"corr_{window}d_{macro_col}"
            corr_df[col_name] = df['fee_metric'].rolling(window=window).corr(df[macro_col])
        
        results[window] = corr_df
    
    logger.info(f"✓ Rolling correlations computed")
    return results


def compute_lag_correlations(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute cross-correlation at various lags (lead/lag analysis).
    
    Args:
        df: DataFrame with fee_metric and macro columns
    
    Returns:
        DataFrame with columns: lag, corr_effr, corr_sofr, corr_ust2y, corr_ust10y
    
    Note:
        Positive lag = macro leads fee
        Negative lag = fee leads macro
    """
    logger.info(f"Computing lag correlations (±{MAX_LAG} days)")
    
    macro_cols = ['effr', 'sofr', 'ust2y', 'ust10y']
    available = [col for col in macro_cols if col in df.columns]
    
    if 'fee_metric' not in df.columns:
        raise ValueError("fee_metric not found")
    
    lags = range(-MAX_LAG, MAX_LAG + 1)
    results = []
    
    for lag in lags:
        row = {'lag': lag}
        
        for macro_col in available:
            shifted = df[macro_col].shift(lag)
            valid = df['fee_metric'].notna() & shifted.notna()
            
            if valid.sum() > 10:
                corr = df.loc[valid, 'fee_metric'].corr(shifted[valid])
                row[f'corr_{macro_col}'] = corr
            else:
                row[f'corr_{macro_col}'] = np.nan
        
        results.append(row)
    
    logger.info(f"✓ Lag correlations computed")
    return pd.DataFrame(results)

