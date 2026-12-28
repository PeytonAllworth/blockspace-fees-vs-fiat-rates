"""Run the exploratory fee revenue and monetary conditions analysis."""

from datetime import datetime, timezone
import logging
import pandas as pd
from src.data.bitcoin import fetch_bitcoin_data
from src.data.macro import fetch_macro_data
from src.features.transform import (
    merge_and_harmonize, engineer_features, compute_rolling_correlations,
    compute_lag_correlations, conditional_associations,
)
from src.plots.charts import generate_all_charts
from src.utils.paths import get_processed_path, get_csv_path, ROOT


def generate_report(weekly, associations, bitcoin_prov, macro_prov, path=None):
    """Report only computed descriptive results and explicit limitations."""
    path = path or ROOT / "report.md"
    observed = weekly.total_fees_btc.dropna()
    lines = [
        "# Exploratory Bitcoin fee revenue and monetary conditions", "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}", "",
        "**Exploratory output, not validated causal findings.**", "",
        "## Data provenance", "", "| Series | Fetch status |", "| --- | --- |",
    ]
    lines.extend(f"| {name} | {status} |" for name, status in {**bitcoin_prov, **macro_prov}.items())
    lines += ["", "## Descriptive sample", "",
              f"- Complete fee weeks: {len(observed)} of {len(weekly)} calendar weeks."]
    if len(observed):
        lines += [f"- Fee observations: {observed.index.min().date()} to {observed.index.max().date()}.",
                  f"- Median weekly total: {observed.median():.4g} BTC.",
                  f"- Mean weekly total: {observed.mean():.4g} BTC."]
    lines += ["", "## Exploratory associations", "",
              "Outcome: weekly change in log(1 + weekly total fees in BTC). "
              "Coefficients are per 10 basis point change in the specified rate. "
              "Conditional models include BTC log return and the previous fee change. "
              "Both specifications use the same longest consecutive complete sample for each rate.",
              "", "| Rate | Specification | Weeks | Coefficient | HAC standard error | Status |",
              "| --- | --- | ---: | ---: | ---: | --- |"]
    for row in associations.itertuples():
        coefficient = f"{row.coefficient_per_10bp:.5g}" if pd.notna(row.coefficient_per_10bp) else "N/A"
        se = f"{row.hac_se:.5g}" if pd.notna(row.hac_se) else "N/A"
        lines.append(f"| {row.rate} | {row.model} | {row.n} | {coefficient} | {se} | {row.status} |")
    lines += ["", "## Interpretation and limitations", "",
              "- Fee revenue is a total in BTC, not a transaction-level fee rate, average fee or measure of urgency.",
              "- Week-ending rate is the last reported observation that week; at least three observations are required. Missing weeks are not imputed.",
              "- Changes, BTC returns and lagged fee changes are descriptive controls. BTC price may transmit policy effects; conditioning on it does not identify causality.",
              "- HAC standard errors use four weekly lags; they do not correct omitted variables, reverse causation, nonstationarity or multiple testing.",
              "- The lag scan examines multiple lags; a peak correlation is not a forecast or evidence that rates cause fees.",
              "- Congestion, transaction mix, protocol events, institutional flows and liquidity conditions remain potential confounders.",
              "- Historical block-level fee rates and security-budget analysis require separately validated node data.",
              "", "## Charts", "", "![Observed fee totals and EFFR](figures/fee_revenue_and_effr.png)",
              "", "![Exploratory lag scan](figures/weekly_lag_scan.png)", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    bitcoin, bitcoin_prov = fetch_bitcoin_data()
    macro, macro_prov = fetch_macro_data()
    daily = merge_and_harmonize(bitcoin, macro)
    weekly = engineer_features(daily)
    if weekly.total_fees_btc.notna().sum() < 2:
        raise ValueError("Insufficient complete daily observations to form weekly totals")
    rolling = compute_rolling_correlations(weekly)
    lags = compute_lag_correlations(weekly)
    associations = conditional_associations(weekly)
    daily.to_csv(get_processed_path("merged_daily.csv"))
    weekly.to_csv(get_processed_path("weekly_panel.csv"))
    for window, frame in rolling.items():
        frame.to_csv(get_csv_path(f"weekly_rolling_{window}w.csv"))
    lags.to_csv(get_csv_path("weekly_lag_correlations.csv"), index=False)
    associations.to_csv(get_csv_path("conditional_associations.csv"), index=False)
    generate_all_charts(weekly, rolling, lags)
    generate_report(weekly, associations, bitcoin_prov, macro_prov)
    logging.info("Exploratory outputs saved; no causal conclusions generated.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    main()
