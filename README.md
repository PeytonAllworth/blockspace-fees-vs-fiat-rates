# Bitcoin Liquidity Economics: Blockspace Fees vs. Fiat Interest Rates

Exploratory economic research on Bitcoin's blockspace fee market, settlement demand, and monetary conditions.

## Research question

Do changes in fiat interest rates and broader monetary conditions coincide with changes in Bitcoin blockspace demand, transaction fee rates, and miner fee revenue?

This builds on my interest in Keynesian liquidity preference and Bitcoin's long-run security budget. Bitcoin transaction fees purchase inclusion in scarce blockspace, whereas interest rates price borrowing over time. The relationship between these mechanisms is a question to investigate, not an established equivalence.

## Current status

**Exploratory prototype — corrected measurement and reproducible workflow.**

The original implementation mislabeled daily total USD fees as an average fee per transaction and reported them in incorrect units. The revised baseline measures total fee revenue directly in BTC and labels every output accordingly. It does not claim that total fee revenue is a fee rate or a direct measure of blockspace urgency.

The code compares changes in weekly fee revenue with changes in traditional reference rates, using complete UTC weeks, explicit missing observations, and a sensitivity comparison conditional on BTC returns and prior fee changes. No causal relationship, forecast, or validated empirical finding is claimed. Regression coefficients and autocorrelation-robust standard errors are exploratory; other confounders and multiple comparisons remain unresolved.

A separate Bitcoin Core extractor provides the starting point for a block-level fee-rate study. Its RPC and aggregation-related logic has offline tests, but real-node extraction and live data availability still require validation.

## Run the public-data baseline

With Python 3.11 or later:

```bash
python -m pip install -r requirements.txt
python run.py
python -m unittest discover -s tests -v
```

The baseline uses Blockchain.com total fees (BTC) and BTC/USD price observations, plus FRED reference rates. Outputs include a daily dataset, a weekly panel, descriptive correlation tables, conditional associations, charts, and a report. It never substitutes synthetic market data. Tests use clearly labeled synthetic fixtures independently of the live pipeline.

## Extract confirmed block statistics

On a synced Bitcoin mainnet node with the relevant historical block data available:

```bash
python extract_blocks.py --start-height 840000 --end-height 840010
```

This writes a small block sample to `data/processed/block_sample.csv` with fee-rate percentiles, fees and subsidy (satoshis), full block weight, and fee share. It does not automatically merge the block sample into the weekly public-data baseline. Review [NODE_ONLY_CAPABILITIES.md](NODE_ONLY_CAPABILITIES.md) before interpreting or expanding the sample.

## Research plan and documentation

- [CRITIQUE.md](CRITIQUE.md) — original measurement problem and remaining limitations.
- [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md) — hypotheses, data sources, and milestones.
- [QUICKSTART.md](QUICKSTART.md) and [STATUS.md](STATUS.md) — execution instructions and validation status.
- [TODO_FOR_PEYTON.md](TODO_FOR_PEYTON.md) — implementation and validation checklist.
- [NODE_ONLY_CAPABILITIES.md](NODE_ONLY_CAPABILITIES.md) — Bitcoin Core extraction and interpretation.

See [Blockchain.com's BTC fee series](https://www.blockchain.com/explorer/charts/transaction-fees), [FRED EFFR](https://fred.stlouisfed.org/series/EFFR), [FRED SOFR](https://fred.stlouisfed.org/series/SOFR), and [Bitcoin Core getblockstats](https://bitcoincore.org/en/doc/30.0.0/rpc/blockchain/getblockstats/).

## Feedback

Feedback on Bitcoin fee-market measurement, data validation, economic interpretation, or reproducible research methods is welcome through GitHub issues.

## License

[MIT License](LICENSE).

**Author:** [Peyton Allworth](https://github.com/PeytonAllworth).
