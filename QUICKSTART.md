# Quick Start Guide

## Installation (2 minutes)

```bash
# Navigate to project
cd /Users/peytonallworth/projects/bitcoin-liquidity-economics

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Run Analysis (Single Command)

```bash
python run.py
```

That's it! No arguments, no flags. Everything runs automatically.

## What Happens

1. **Fetches data** with three-tier fallback (live → cache → seed)
   - Bitcoin fees & price
   - EFFR, SOFR, Treasury yields

2. **Processes data**
   - Daily harmonization
   - Feature engineering (z-scores, Policy Divergence Index)
   - Rolling correlations (30D, 90D, 180D, 365D)
   - Lag correlations (±180 days)

3. **Generates outputs**
   - 📊 Charts in `out/charts/` (PNG + SVG)
   - 📁 CSV data in `out/csv/`
   - 📄 Report in `report.md`
   - 💾 Processed data in `data/processed/`

## Key Outputs

### Charts Generated
- `fee_vs_effr.png` - Bitcoin fees vs EFFR (log scale)
- `fee_vs_sofr.png` - Bitcoin fees vs SOFR
- `fee_vs_ust2y.png` - Bitcoin fees vs 2Y Treasury
- `fee_vs_ust10y.png` - Bitcoin fees vs 10Y Treasury
- `policy_divergence_index.png` - z(fee) - z(effr)
- `rolling_corr_*.png` - Time-varying correlations
- `lag_correlation_scan.png` - Lead/lag analysis
- `term_spread.png` - 10Y-2Y Treasury spread

### CSV Exports
- `merged_daily.csv` - Full dataset
- `rolling_corr_*d.csv` - Rolling correlation series
- `lag_correlations.csv` - Cross-correlation at all lags

### Report
- `report.md` - Auto-generated with provenance and findings

## Configuration

Edit `config.py` to customize:
- Rolling window sizes
- Lag range
- Chart settings (log scale, annotations)
- Bitcoin event dates

## Data Provenance

The study tracks where each dataset came from:
- 🟢 **live** - Fetched from API just now
- 🟡 **cache** - Using cached copy (< 1 day old)
- 🔴 **seed** - Using seed data (APIs unavailable)

Check `report.md` for provenance of current run.

## Offline Mode

If internet is unavailable or APIs are down:
- Automatically falls back to cached data
- If cache is empty, uses seed data
- **Study always produces output**

## Viewing Results

```bash
# Open charts folder
open out/charts/

# View report
open report.md

# View specific chart
open out/charts/fee_vs_effr.png
```

## Troubleshooting

### "Module not found"
```bash
# Make sure venv is activated
source venv/bin/activate
```

### "No data available"
- Check internet connection
- APIs may be down → will use cache/seed automatically
- Seed data is always available as last resort

### Charts look empty
- Seed data is minimal (10 rows) for demo
- Connect to internet for full historical data

## Next Steps

1. Run `python run.py`
2. Check `out/charts/` for visualizations
3. Read `report.md` for findings
4. Analyze CSV exports in `out/csv/`
5. Customize `config.py` if desired

## Full Documentation

See `README.md` for:
- Detailed methodology
- Economic interpretation
- Limitations
- Future work
- Citation info

## License

MIT License - See `LICENSE` file

