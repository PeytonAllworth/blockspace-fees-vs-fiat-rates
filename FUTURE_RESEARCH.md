# Future investigation: Bitcoin blockspace fees and fiat interest rates

## Purpose

Test whether Bitcoin-native measures of blockspace demand and transaction inclusion costs are associated with changes in monetary conditions. A second objective is to understand what fee-market behavior implies for the composition of the mining security budget.

This research builds on my interest in Keynesian liquidity preference, but the analogy is not a conclusion: transaction fees purchase inclusion in scarce blockspace, while interest rates price borrowing over time. The empirical study should establish whether there is a relationship before interpreting it economically.

## 1. Define the questions and scope

- **H1:** Bitcoin fee pressure is associated with changes in fiat monetary conditions.
- **H2:** Any relationship varies across market regimes and is sensitive to Bitcoin-specific activity and congestion.
- **H3:** Fee revenue relative to subsidy is useful for studying the composition of miner revenue independently of any macroeconomic relationship.

The initial fee-series label mismatch has been corrected in the public-data baseline. That baseline now analyzes BTC-denominated weekly fee revenue and rate changes, with simple conditional associations. It remains distinct from the proposed block-level fee-rate study.

Begin with a narrow historical sample and expand only after the extraction and validation process works. Null results are valid results.

## 2. Build a minimal Bitcoin-native dataset

**Primary source:** a synced Bitcoin Core node with the relevant historical block data available.

- Use `getblockstats` to extract the metrics supported by the installed Bitcoin Core version.
- Start with block height, timestamp, transaction count, fee-rate percentiles, total fees, subsidy and block weight.
- Keep fees and subsidy in satoshis; keep fee rates in sat/vB. Use full block weight from `getblock` for utilization; `getblockstats.total_weight` excludes coinbase. Define the denominator explicitly.
- Organize the data into a reproducible daily UTC panel. Document aggregation and weighting: aggregating per-block percentiles is not the same as computing a percentile across all transactions in a day.
- Calculate fee share of block revenue as fees / (fees + subsidy). If also reporting the fee-to-subsidy ratio, label it separately.
- Validate a small sample against independent block explorers and known protocol events. Record missing data rather than treating it as zero.

**Deliverable:** a validated sample CSV, data dictionary and tests. The extraction script (`extract_blocks.py`) and mocked RPC tests are implemented; a real sample and independent validation remain outstanding. Do not publish real node credentials.

Reference: [Bitcoin Core RPC documentation: getblockstats](https://bitcoincore.org/en/doc/30.0.0/rpc/blockchain/getblockstats/).

## 3. Add macroeconomic series

- Obtain effective federal funds rate (EFFR) and secured overnight financing rate (SOFR) data from the New York Fed.
- Consider two- and ten-year Treasury yields as additional series after the baseline is complete.
- Align observations carefully. Bitcoin trades continuously while the reference rates follow business-day calendars; use business-day alignment as an initial baseline and explicitly test any alternative convention.
- Keep the primary Bitcoin fee measure BTC-native. Examine USD-denominated fees separately, since conversion may create an apparent relationship through BTC/USD price movements.
- Record sources, series identifiers, observation dates, revisions, and retrieval dates.

**Deliverable:** a documented merged panel and a reproducible data preparation notebook.

Primary sources: [EFFR](https://www.newyorkfed.org/markets/reference-rates/effr), [SOFR](https://www.newyorkfed.org/markets/reference-rates/sofr).

## 4. Test the hypotheses

1. Inspect distributions, gaps and structural breaks before running regressions or correlations.
2. Plot the raw series and compare levels, changes and rolling relationships. Test for nonstationarity before interpreting correlations in levels.
3. Select an economically defensible specification before examining results. Account for autocorrelation, potential confounders, and multiple comparisons.
4. Check robustness to different windows, fee definitions, calendar conventions and known Bitcoin-specific activity events.
5. Separate predictive association from causal inference. A lead-lag pattern or apparent correlation does not establish a transmission mechanism.
6. Report uncertainty, failed specifications and null results alongside any interesting findings.

**Deliverable:** a reproducible exploratory notebook, charts, tables and a short research memo with limitations.

## 5. Extend only after validating the baseline

Potential follow-on work:

- Collect prospective mempool snapshots to measure fee pressure by urgency band and backlog. Historical confirmed blocks alone cannot reconstruct the full historical mempool.
- Explore next-block inclusion costs, transaction-level fee distributions, and demand segmentation.
- Investigate fee revenue and subsidy changes around halvings, recognizing that revenue is only one part of network security.
- Explore UTXO liquidity measures, Lightning channel capacity and stablecoin activity where credible data and economic interpretations are available. Public channel capacity is not a complete measure of Lightning liquidity or payment volume.
- Consider macro liquidity measures, exchange activity, market volatility and other controls only where a clear hypothesis and reliable data justify their inclusion.
- Revisit the Keynesian liquidity-preference analogy and the longer-run security-budget implications in light of evidence, rather than trying to confirm a predetermined thesis.

## Working sequence

| Milestone | Target output |
|---|---|
| 1. Scope and setup | Research questions, node access, units and sample period |
| 2. Extraction and validation | Small auditable block dataset and tests |
| 3. Data integration | Macro panel and reproducible analysis |
| 4. Interpretation | Findings memo, limitations and next research questions |

These are milestones, not fixed deadlines. The priority is a credible, reproducible small study before scaling to a complex model.

## Completion criteria

- A reviewer can reproduce the sample and verify the units, dates, data provenance and aggregation.
- Hypotheses are distinguished from observed results.
- Sensitivity checks and methodological limitations are documented.
- Conclusions are proportionate to the data and the identification strategy.
- The code and supporting analysis can be independently reviewed.

This file is the prioritized plan for the next research iteration; the implementation checklist is in [TODO_FOR_PEYTON.md](TODO_FOR_PEYTON.md).
