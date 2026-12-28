# Quick start

The public-data baseline is an exploratory study of total fee revenue in BTC, not transaction fee rates.

```bash
git clone https://github.com/PeytonAllworth/blockspace-fees-vs-fiat-rates.git
cd blockspace-fees-vs-fiat-rates
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python run.py
```

On Windows, activate the environment using the appropriate shell command for `.venv`.

Live inputs are required on the first run; subsequently, real cached observations can be used if an endpoint fails. Stale cache is explicitly marked. Synthetic data is restricted to offline tests and is not used by the real pipeline.

## Outputs

- `data/processed/merged_daily.csv`: original calendar-aligned daily observations.
- `data/processed/weekly_panel.csv`: weekly totals (BTC), implied USD totals, official rates and changes.
- `out/csv/weekly_rolling_*w.csv`: rolling correlations of weekly changes.
- `out/csv/weekly_lag_correlations.csv`: exploratory signed lag correlations and sample counts.
- `out/csv/conditional_associations.csv`: unadjusted and conditional coefficients with four-lag HAC standard errors.
- `figures/` and `report.md`: local exploratory charts and report.

No missing fee days or monetary observations are forward-filled. Weeks with fewer than seven fee observations are excluded from fee totals. A week-ending reference rate uses the last reported observation with at least three observations in that week. Week-to-week changes preserve the calendar.

## Bitcoin Core sample (optional)

```bash
python extract_blocks.py --start-height 840000 --end-height 840010
```

This requires a synced mainnet node and Bitcoin Core CLI access to the relevant blocks and undo data. If necessary, use `--datadir` to select the local data directory. The dedicated block output is not yet integrated into the public-data baseline.

See [CRITIQUE.md](CRITIQUE.md) for limitations and [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md) for planned validation.
