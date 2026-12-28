# Bitcoin Liquidity Economics: Blockspace Fees vs. Fiat Interest Rates

Exploratory economic research on Bitcoin's blockspace fee market, settlement demand, and monetary conditions.

## Research question

Do changes in fiat interest rates and broader monetary conditions coincide with changes in Bitcoin blockspace demand, transaction fee rates, and miner fee revenue?

This builds on my interest in Keynesian liquidity preference and Bitcoin's long-run security budget. Bitcoin transaction fees purchase inclusion in scarce blockspace, whereas interest rates price borrowing over time. The relationship between these mechanisms is a question to investigate, not an established equivalence.

## Current status

**Work in progress — methodological revision.**

The initial Python pipeline compared publicly available aggregate Bitcoin transaction fee data with macroeconomic time series. The initial charts were removed because aggregate fee measures alone were insufficient to support the proposed comparison.

No validated empirical conclusion or causal relationship is claimed. The existing code is an exploratory prototype, retained as a starting point for further investigation.

## Next research iteration

1. Build a reproducible dataset of confirmed block fee rates, block weight, miner fees, and subsidy data using Bitcoin Core.
2. Align Bitcoin-native measurements with documented monetary and financial time series.
3. Establish descriptive results and evaluate alternative explanations, including Bitcoin-specific demand shocks and market regimes.
4. Investigate implications for miner fee revenue and the long-run security budget, while distinguishing observed relationships from economic interpretation.

See **[FUTURE_RESEARCH.md](FUTURE_RESEARCH.md)** for the research design, data sources, hypotheses, methodological safeguards, and milestones.

## Repository contents

- `src/`, `config.py`, `run.py` — initial data acquisition and analysis prototype.
- [CRITIQUE.md](CRITIQUE.md) — methodological critique from the earlier iteration.
- [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md) — prioritized plan for subsequent investigation.
- [QUICKSTART.md](QUICKSTART.md) and [STATUS.md](STATUS.md) — earlier project documentation, which may not reflect the revised research plan.

## Running the initial prototype

The original entry point is retained for reference:

```bash
python -m pip install -r requirements.txt
python run.py
```

The prototype and its external data dependencies have not been revalidated as part of this documentation revision. Its outputs should not be treated as research findings.

## Feedback

Feedback on Bitcoin fee-market measurement, data validation, economic interpretation, or reproducible research methods is welcome through GitHub issues.

## License

[MIT License](LICENSE).

**Author:** [Peyton Allworth](https://github.com/PeytonAllworth).
