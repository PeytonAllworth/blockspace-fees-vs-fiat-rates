# Methodological review of the initial prototype

This is an assessment of limitations and proposed corrections, not a report of validated statistical findings. The prior charts were withdrawn pending a better research design.

## 1. Source definitions and units

A concrete problem in the initial implementation: `config.py` assigns the Blockchain.info `transaction-fees-usd` endpoint to `avg_fee_usd`, and `src/data/bitcoin.py` uses that label for the returned observations. The provider describes this series as a daily **total** of transaction fees, converted to USD, not an average per transaction. See its [chart methodology](https://www.blockchain.com/explorer/charts/transaction-fees-usd).

This must be corrected before using the series. A daily fee total, average fee per transaction and fee rate in sat/vB are different measures. A USD series also incorporates movements in the BTC/USD exchange rate. Even a correctly defined daily average would not measure the price per unit of blockspace or the distribution of inclusion bids.

The source definitions, observation frequency, timestamp alignment, revisions and data provenance should be verified. Cache availability does not establish data validity.

## 2. Economic interpretation

Bitcoin fees are prices for scarce transaction inclusion; EFFR and SOFR are overnight borrowing rates, while Treasury yields measure returns on debt. Comparing them may reveal associations, but it does not make them equivalent economic quantities.

The baseline question is whether BTC-native transaction fee rates and blockspace use are associated with monetary conditions. It should not assume fee-rate percentiles are a term structure of interest rates, that fee spreads directly measure liquidity stress, or that observed block utilization establishes users' motives.

## 3. Time-series limitations

Rolling correlations, lag scans, and differences between standardized series are descriptive. Nonstationarity, common shocks, autocorrelation, structural breaks, the choice of window and multiple comparisons can create misleading patterns. None of these concerns proves that a particular observed correlation is spurious; that requires empirical investigation.

Separate levels from changes, define a small baseline specification, justify controls, and report sensitivity and uncertainty. Timestamp conventions matter because Bitcoin observations are continuous while monetary reference rates follow business-day calendars.

## 4. Prioritized measurement

| Measure | Role |
|---|---|
| Confirmed fee rates (sat/vB), fee-rate percentiles | Price of blockspace and distribution of included fee rates |
| Full block weight | Block utilization relative to the weight limit |
| Total fees and subsidy (satoshis) | Composition of available block revenue |
| Transaction counts and dates | Aggregation, sample validation |
| EFFR, SOFR and Treasury yields | Monetary and financial comparison series |

Additional measures such as prospective mempool depth by fee band, UTXO age, exchange flows, Lightning channel capacity, stablecoin transfers and derivatives data are potential extensions, not prerequisites. Each would need a distinct definition, data source, and motivation. Confirmed blocks cannot reveal the full set of historical unconfirmed bids, and public Lightning channel capacity is not total network liquidity or payment volume.

Fee revenue is relevant to the security budget, but cannot independently establish miner profitability, hashrate, attack costs or network security.

## 5. Revised direction

Use a small Bitcoin Core-derived dataset, document every metric, and validate it before scaling. Revisit the macroeconomic hypothesis only after the measurements are reliable. See [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md) for the proposed milestones and completion criteria.

The earlier research notes and original implementation remain accessible through Git history. The present document supersedes the earlier methodological critique.
