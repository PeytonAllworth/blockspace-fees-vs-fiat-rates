# Research implementation checklist

Checked items identify implementation work, not verified market findings. The research design and scope are in [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md).

## 1. Audit the prototype

- [x] Replace the mislabeled fee variable with BTC-denominated total fee revenue and correct output units.
- [ ] Verify each source's units, sampling frequency, coverage, and cache behavior.
- [ ] Add a source dictionary and keep raw observations separate from derived metrics.

## 2. Extract and validate Bitcoin data

- [ ] Set up access to Bitcoin Core with the historical data required for the chosen block range.
- [x] Implement a block-sample extractor using `getblockstats` and `getblock`.
- [ ] Run the extractor on a live node; see [NODE_ONLY_CAPABILITIES.md](NODE_ONLY_CAPABILITIES.md).
- [x] Provide block height, hash, Unix timestamp, transaction count, fee-rate percentiles, fees, subsidy, and weight in the CSV schema.
- [x] Test satoshi units, fee share and full block weight using mocked RPC responses.
- [ ] Compare a randomly selected subset against an independent block explorer.
- [ ] Report unavailable data explicitly; never turn extraction errors into zero fees.

## 3. Build the daily panel

- [ ] Define the aggregation and weighting method for per-block observations.
- [ ] Align the Bitcoin dataset with official monetary rate observations.
- [x] Separate BTC-native fee totals from implied USD values in the public-data baseline.
- [ ] Record observation dates, retrieval dates and assumptions.

## 4. Analyze and document

- [ ] Inspect distributions, missingness, structural changes and time-series properties.
- [ ] Evaluate the stated hypotheses and sensitivity to alternative specifications.
- [x] Generate a report of descriptive measures and exploratory associations without predetermined empirical claims.
- [ ] Validate the live results and uncertainty estimates.
- [ ] Make a small reproducible dataset, documented analysis and limitations memo available for review.

## Later extensions

Historical mempool archives, UTXO metrics, Lightning, stablecoin activity and additional controls should be considered only when a clear question and usable data justify them. Specific feedback from experienced researchers may help refine the methods.
