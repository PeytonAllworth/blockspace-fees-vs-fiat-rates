# Research implementation checklist

The following tasks are proposed, not completed. The research design and scope are in [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md).

## 1. Audit the prototype

- [ ] Correct the legacy `avg_fee_usd` label or replace the source with a properly defined fee-per-transaction measure.
- [ ] Verify each source's units, sampling frequency, coverage, and cache behavior.
- [ ] Add a source dictionary and keep raw observations separate from derived metrics.

## 2. Extract and validate Bitcoin data

- [ ] Set up access to Bitcoin Core with the historical data required for the chosen block range.
- [ ] Extract a small sample using `getblockstats` and `getblock`; see [NODE_ONLY_CAPABILITIES.md](NODE_ONLY_CAPABILITIES.md).
- [ ] Store block height, hash, UTC timestamp, transaction count, fee-rate percentiles, fees, subsidy, and weight.
- [ ] Test integer satoshi units, fee share, and full block weight.
- [ ] Compare a randomly selected subset against an independent block explorer.
- [ ] Report unavailable data explicitly; never turn extraction errors into zero fees.

## 3. Build the daily panel

- [ ] Define the aggregation and weighting method for per-block observations.
- [ ] Align the Bitcoin dataset with official monetary rate observations.
- [ ] Keep BTC-native measurements separate from USD-denominated values.
- [ ] Record observation dates, retrieval dates and assumptions.

## 4. Analyze and document

- [ ] Inspect distributions, missingness, structural changes and time-series properties.
- [ ] Evaluate the stated hypotheses and sensitivity to alternative specifications.
- [ ] Report evidence, uncertainty and null results without implying causation.
- [ ] Make a small reproducible dataset, documented analysis and limitations memo available for review.

## Later extensions

Historical mempool archives, UTXO metrics, Lightning, stablecoin activity and additional controls should be considered only when a clear question and usable data justify them. Specific feedback from experienced researchers may help refine the methods.
