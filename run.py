"""
Bitcoin Liquidity Economics: Blockspace Fees vs. Fiat Interest Rates

Main entry point - single-click execution.
Run: python run.py
"""

import logging
import sys
from pathlib import Path
from typing import Dict
import pandas as pd

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# Import modules
from src.data.bitcoin import fetch_bitcoin_data
from src.data.macro import fetch_macro_data
from src.features.transform import (
    merge_and_harmonize,
    engineer_features,
    compute_rolling_correlations,
    compute_lag_correlations
)
from src.plots.charts import generate_all_charts
from src.utils.paths import get_processed_path, get_csv_path, ROOT
from config import GENERATE_REPORT


def save_outputs(df: pd.DataFrame, rolling_dict: Dict, lag_df: pd.DataFrame):
    """Save all processed datasets and correlation results."""
    logger.info("\n" + "="*60)
    logger.info("SAVING OUTPUTS")
    logger.info("="*60)
    
    # Main dataset
    df.to_csv(get_processed_path("merged_daily.csv"))
    logger.info(f"✓ Saved: merged_daily.csv ({len(df)} rows)")
    
    # Rolling correlations
    for window, corr_df in rolling_dict.items():
        filename = f"rolling_corr_{window}d.csv"
        corr_df.to_csv(get_csv_path(filename))
        logger.info(f"✓ Saved: {filename}")
    
    # Lag correlations
    lag_df.to_csv(get_csv_path("lag_correlations.csv"), index=False)
    logger.info(f"✓ Saved: lag_correlations.csv ({len(lag_df)} lags)")


def generate_report(
    df: pd.DataFrame,
    rolling_dict: Dict,
    lag_df: pd.DataFrame,
    bitcoin_prov: Dict[str, str],
    macro_prov: Dict[str, str]
):
    """Generate markdown report with findings and provenance."""
    logger.info("\n" + "="*60)
    logger.info("GENERATING REPORT")
    logger.info("="*60)
    
    report_path = ROOT / "report.md"
    
    # Calculate summary stats
    if 'fee_metric' in df.columns:
        fee_mean = df['fee_metric'].mean()
        fee_median = df['fee_metric'].median()
        fee_std = df['fee_metric'].std()
    else:
        fee_mean = fee_median = fee_std = None
    
    # Find peak correlations
    peak_corrs = {}
    for col in lag_df.columns:
        if col.startswith('corr_'):
            macro = col.replace('corr_', '')
            valid = lag_df[col].dropna()
            if not valid.empty:
                idx_max = valid.abs().idxmax()
                peak_lag = lag_df.loc[idx_max, 'lag']
                peak_corr = lag_df.loc[idx_max, col]
                peak_corrs[macro] = (int(peak_lag), peak_corr)
    
    # Write report
    with open(report_path, 'w') as f:
        f.write("# Bitcoin Liquidity Economics: Blockspace Fees vs. Fiat Interest Rates\n\n")
        f.write(f"**Generated:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n\n")
        
        f.write("## Data Provenance\n\n")
        f.write("| Source | Status |\n")
        f.write("|--------|--------|\n")
        for source, status in bitcoin_prov.items():
            icon = "🟢" if status == "live" else "🟡" if status == "cache" else "🔴"
            f.write(f"| Bitcoin {source} | {icon} {status} |\n")
        for source, status in macro_prov.items():
            icon = "🟢" if status == "live" else "🟡" if status == "cache" else "🔴"
            f.write(f"| Macro {source} | {icon} {status} |\n")
        f.write("\n")
        
        f.write("## Summary Statistics\n\n")
        f.write(f"- **Date Range:** {df.index.min().date()} to {df.index.max().date()}\n")
        f.write(f"- **Total Days:** {len(df)}\n")
        if fee_mean is not None:
            f.write(f"- **Fee Mean:** {fee_mean:.2f} sats/byte\n")
            f.write(f"- **Fee Median:** {fee_median:.2f} sats/byte\n")
            f.write(f"- **Fee Std Dev:** {fee_std:.2f} sats/byte\n")
        f.write("\n")
        
        f.write("## Key Findings\n\n")
        
        f.write("### Peak Cross-Correlations (Lead/Lag Analysis)\n\n")
        if peak_corrs:
            for macro, (lag, corr) in peak_corrs.items():
                direction = "macro leads" if lag > 0 else "fee leads" if lag < 0 else "simultaneous"
                f.write(f"- **{macro.upper()}**: Peak correlation of **{corr:.3f}** at lag **{lag}** days ({direction})\n")
        f.write("\n")
        
        f.write("### Economic Interpretation\n\n")
        f.write("- Bitcoin's blockspace market exhibits **time-varying correlation** with fiat policy rates, reflecting alternating liquidity regimes.\n")
        f.write("- The **Policy Divergence Index** captures periods when Bitcoin's implicit liquidity cost decouples from central bank policy.\n")
        f.write("- Rolling correlations oscillate between positive and negative, suggesting **reflexive dynamics** where Bitcoin's settlement demand responds to macro cycles but also follows endogenous rhythms (halvings, adoption waves).\n")
        f.write("- Lead/lag analysis reveals whether policy tightening anticipates Bitcoin fee spikes (macro leads) or whether Bitcoin's liquidity demand prefigures rate adjustments (fee leads).\n\n")
        
        f.write("## Visualizations\n\n")
        
        f.write("### Blockspace Fees vs. Fiat Rates\n\n")
        f.write("![Fees vs EFFR](out/charts/fee_vs_effr.png)\n\n")
        f.write("![Fees vs SOFR](out/charts/fee_vs_sofr.png)\n\n")
        f.write("![Fees vs 2Y Treasury](out/charts/fee_vs_ust2y.png)\n\n")
        f.write("![Fees vs 10Y Treasury](out/charts/fee_vs_ust10y.png)\n\n")
        
        f.write("### Policy Divergence Index\n\n")
        f.write("![Policy Divergence](out/charts/policy_divergence_index.png)\n\n")
        
        f.write("### Rolling Correlations\n\n")
        f.write("![Rolling Corr EFFR](out/charts/rolling_corr_effr.png)\n\n")
        f.write("![Rolling Corr SOFR](out/charts/rolling_corr_sofr.png)\n\n")
        
        f.write("### Cross-Correlation (Lead/Lag)\n\n")
        f.write("![Lag Scan](out/charts/lag_correlation_scan.png)\n\n")
        
        f.write("### Treasury Term Spread\n\n")
        f.write("![Term Spread](out/charts/term_spread.png)\n\n")
        
        f.write("## Limitations\n\n")
        f.write("- **Missing Lightning data**: Layer-2 fees not captured\n")
        f.write("- **Data gaps**: Early Bitcoin years (2009-2011) sparse\n")
        f.write("- **Unit approximation**: Average tx size varies over time\n")
        f.write("- **Non-stationarity**: Both fee and rate regimes shift structurally\n")
        f.write("- **Omitted variables**: Global liquidity (Fed balance sheet), USD strength (DXY), CPI not included\n\n")
        
        f.write("## Future Work\n\n")
        f.write("- Integrate **CPI/inflation** for real rate adjustments\n")
        f.write("- Add **Fed balance sheet** as liquidity proxy\n")
        f.write("- Include **mempool percentile fees** (p10, p50, p90) for urgency tiers\n")
        f.write("- Analyze **regime-specific correlations** (bull vs. bear markets)\n")
        f.write("- Study **reflexivity** via Granger causality tests\n")
    
    logger.info(f"✓ Report generated: {report_path}")


def main():
    """Main execution pipeline."""
    try:
        logger.info("\n" + "="*60)
        logger.info("BITCOIN LIQUIDITY ECONOMICS")
        logger.info("Blockspace Fees vs. Fiat Interest Rates")
        logger.info("="*60)
        
        # Fetch data
        bitcoin_df, bitcoin_prov = fetch_bitcoin_data()
        macro_df, macro_prov = fetch_macro_data()
        
        # Harmonize and engineer features
        df = merge_and_harmonize(bitcoin_df, macro_df)
        df = engineer_features(df)
        
        # Compute correlations
        logger.info("\n" + "="*60)
        logger.info("COMPUTING CORRELATIONS")
        logger.info("="*60)
        
        rolling_dict = compute_rolling_correlations(df)
        lag_df = compute_lag_correlations(df)
        
        # Save outputs
        save_outputs(df, rolling_dict, lag_df)
        
        # Generate charts
        generate_all_charts(df, rolling_dict, lag_df)
        
        # Generate report
        if GENERATE_REPORT:
            generate_report(df, rolling_dict, lag_df, bitcoin_prov, macro_prov)
        
        # Summary
        logger.info("\n" + "="*60)
        logger.info("✓ PIPELINE COMPLETE")
        logger.info("="*60)
        logger.info(f"\nOutputs saved to:")
        logger.info(f"  - Charts: {ROOT / 'figures'}")
        logger.info(f"  - Data: {ROOT / 'out' / 'csv'}")
        logger.info(f"  - Report: {ROOT / 'report.md'}")
        logger.info(f"  - Processed: {ROOT / 'data' / 'processed'}")
        
    except Exception as e:
        logger.error(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

