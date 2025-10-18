"""Chart generation for all visualizations."""

import logging
from typing import Dict
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

from config import LOG_FEES, ANNOTATE_EVENTS, CHART_DPI, CHART_FIGSIZE
from ..utils.paths import get_chart_path
from ..utils.annotate import add_bitcoin_events

logger = logging.getLogger(__name__)


def plot_fee_vs_rate(
    df: pd.DataFrame,
    rate_col: str,
    rate_label: str,
    output_name: str
):
    """
    Plot Bitcoin fee metric vs a macro rate (dual y-axis).
    
    Args:
        df: DataFrame with fee_metric and rate column
        rate_col: Column name for rate
        rate_label: Display label
        output_name: Output filename (without extension)
    """
    fig, ax1 = plt.subplots(figsize=CHART_FIGSIZE)
    
    # Fee on left axis
    color1 = 'tab:blue'
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Bitcoin Blockspace Fee (sats/byte)', color=color1)
    ax1.plot(df.index, df['fee_metric'], color=color1, linewidth=1, alpha=0.7)
    ax1.tick_params(axis='y', labelcolor=color1)
    
    if LOG_FEES:
        ax1.set_yscale('log')
    
    # Rate on right axis
    ax2 = ax1.twinx()
    color2 = 'tab:red'
    ax2.set_ylabel(f'{rate_label} (%)', color=color2)
    ax2.plot(df.index, df[rate_col], color=color2, linewidth=1, alpha=0.7)
    ax2.tick_params(axis='y', labelcolor=color2)
    
    # Format x-axis
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax1.xaxis.set_major_locator(mdates.YearLocator(2))
    
    # Event annotations
    if ANNOTATE_EVENTS:
        add_bitcoin_events(ax1)
    
    # Title
    title = f"Bitcoin Blockspace Fees vs. {rate_label}"
    if LOG_FEES:
        title += " (Log Scale)"
    ax1.set_title(title, fontsize=14, fontweight='bold')
    
    # Grid
    ax1.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save
    plt.savefig(get_chart_path(f"{output_name}.png"), dpi=CHART_DPI, bbox_inches='tight')
    plt.savefig(get_chart_path(f"{output_name}.svg"), bbox_inches='tight')
    plt.close()
    
    logger.info(f"✓ Saved: {output_name}.png/.svg")


def plot_policy_divergence(df: pd.DataFrame):
    """
    Plot Policy Divergence Index time series.
    
    Args:
        df: DataFrame with policy_divergence_index column
    """
    fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
    
    ax.plot(df.index, df['policy_divergence_index'], linewidth=1, color='purple', alpha=0.7)
    ax.axhline(0, color='black', linestyle='-', linewidth=0.5, alpha=0.5)
    
    ax.set_xlabel('Date')
    ax.set_ylabel('Divergence (z-score units)')
    ax.set_title('Policy Divergence Index: z(Bitcoin Fees) - z(EFFR)', fontsize=14, fontweight='bold')
    
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    
    if ANNOTATE_EVENTS:
        add_bitcoin_events(ax)
    
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    plt.savefig(get_chart_path("policy_divergence_index.png"), dpi=CHART_DPI, bbox_inches='tight')
    plt.savefig(get_chart_path("policy_divergence_index.svg"), bbox_inches='tight')
    plt.close()
    
    logger.info("✓ Saved: policy_divergence_index.png/.svg")


def plot_rolling_correlations(rolling_dict: Dict[int, pd.DataFrame], macro_col: str):
    """
    Plot rolling correlations for different windows.
    
    Args:
        rolling_dict: Dictionary of window → correlation DataFrame
        macro_col: Macro column name
    """
    fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
    
    for window in sorted(rolling_dict.keys()):
        col_name = f"corr_{window}d_{macro_col}"
        if col_name in rolling_dict[window].columns:
            ax.plot(rolling_dict[window].index, rolling_dict[window][col_name],
                   linewidth=1, alpha=0.7, label=f'{window}D')
    
    ax.axhline(0, color='black', linestyle='-', linewidth=0.5, alpha=0.5)
    ax.set_xlabel('Date')
    ax.set_ylabel('Pearson Correlation')
    ax.set_title(f'Rolling Correlation: Bitcoin Fees vs. {macro_col.upper()}',
                fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    
    plt.tight_layout()
    
    filename = f"rolling_corr_{macro_col}"
    plt.savefig(get_chart_path(f"{filename}.png"), dpi=CHART_DPI, bbox_inches='tight')
    plt.savefig(get_chart_path(f"{filename}.svg"), bbox_inches='tight')
    plt.close()
    
    logger.info(f"✓ Saved: {filename}.png/.svg")


def plot_lag_correlations(lag_df: pd.DataFrame):
    """
    Plot cross-correlation vs lag for all macro variables.
    
    Args:
        lag_df: DataFrame with lag and corr_* columns
    """
    fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
    
    labels = {'effr': 'EFFR', 'sofr': 'SOFR', 'ust2y': '2Y UST', 'ust10y': '10Y UST'}
    
    for macro_col in ['effr', 'sofr', 'ust2y', 'ust10y']:
        col_name = f'corr_{macro_col}'
        if col_name in lag_df.columns:
            ax.plot(lag_df['lag'], lag_df[col_name],
                   linewidth=1.5, alpha=0.7, label=labels.get(macro_col, macro_col.upper()))
    
    ax.axhline(0, color='black', linestyle='-', linewidth=0.5, alpha=0.5)
    ax.axvline(0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    
    ax.set_xlabel('Lag (days, positive = macro leads)')
    ax.set_ylabel('Pearson Correlation')
    ax.set_title('Cross-Correlation: Bitcoin Fees vs. Fiat Rates (Lead/Lag)',
                fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    plt.savefig(get_chart_path("lag_correlation_scan.png"), dpi=CHART_DPI, bbox_inches='tight')
    plt.savefig(get_chart_path("lag_correlation_scan.svg"), bbox_inches='tight')
    plt.close()
    
    logger.info("✓ Saved: lag_correlation_scan.png/.svg")


def plot_term_spread(df: pd.DataFrame):
    """
    Plot Treasury term spread (10Y-2Y).
    
    Args:
        df: DataFrame with term_spread column
    """
    if 'term_spread' not in df.columns:
        logger.warning("Term spread not available, skipping chart")
        return
    
    fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
    
    ax.plot(df.index, df['term_spread'], linewidth=1, color='green', alpha=0.7)
    ax.axhline(0, color='red', linestyle='--', linewidth=1, alpha=0.5, label='Inversion')
    
    ax.set_xlabel('Date')
    ax.set_ylabel('Spread (percentage points)')
    ax.set_title('Treasury Term Spread: 10Y - 2Y', fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    
    if ANNOTATE_EVENTS:
        add_bitcoin_events(ax)
    
    plt.tight_layout()
    
    plt.savefig(get_chart_path("term_spread.png"), dpi=CHART_DPI, bbox_inches='tight')
    plt.savefig(get_chart_path("term_spread.svg"), bbox_inches='tight')
    plt.close()
    
    logger.info("✓ Saved: term_spread.png/.svg")


def generate_all_charts(
    df: pd.DataFrame,
    rolling_dict: Dict[int, pd.DataFrame],
    lag_df: pd.DataFrame
):
    """
    Generate all charts for the study.
    
    Args:
        df: Main processed DataFrame
        rolling_dict: Rolling correlation results
        lag_df: Lag correlation results
    """
    logger.info("\n" + "="*60)
    logger.info("GENERATING CHARTS")
    logger.info("="*60)
    
    # Fee vs rate dual-axis plots
    rate_configs = [
        ('effr', 'EFFR (Effective Federal Funds Rate)', 'fee_vs_effr'),
        ('sofr', 'SOFR (Secured Overnight Financing Rate)', 'fee_vs_sofr'),
        ('ust2y', '2-Year Treasury Yield', 'fee_vs_ust2y'),
        ('ust10y', '10-Year Treasury Yield', 'fee_vs_ust10y'),
    ]
    
    for rate_col, rate_label, output_name in rate_configs:
        if rate_col in df.columns:
            plot_fee_vs_rate(df, rate_col, rate_label, output_name)
    
    # Policy divergence
    if 'policy_divergence_index' in df.columns:
        plot_policy_divergence(df)
    
    # Rolling correlations
    for rate_col, _, _ in rate_configs:
        if rate_col in df.columns:
            plot_rolling_correlations(rolling_dict, rate_col)
    
    # Lag correlations
    plot_lag_correlations(lag_df)
    
    # Term spread
    plot_term_spread(df)
    
    logger.info("\n✓ All charts generated")

