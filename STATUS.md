# Project status

**Exploratory prototype; methodological revision underway.** No empirical findings have been validated.

## Retained work

- Python pipeline for fetching and combining Bitcoin and macroeconomic time series.
- Initial feature engineering, rolling and lagged correlations, and visualization code.
- Research question, methodological critique, and prioritized follow-up design.

The original charts were withdrawn because the data and methods did not adequately support the proposed interpretation. The underlying code is retained as a learning and research starting point.

## Known limitations

- The legacy fee series uses a total-transaction-fees endpoint under an average-fee label. See [CRITIQUE.md](CRITIQUE.md).
- Confirmed Bitcoin fee rates and block utilization have not yet been integrated into the prototype.
- Data definitions, source coverage, cache freshness and time-series assumptions require validation.
- Correlation alone cannot establish a monetary transmission mechanism.

## Next milestone

Build and validate a small Bitcoin Core-derived block dataset before expanding the analysis. See [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md) and [TODO_FOR_PEYTON.md](TODO_FOR_PEYTON.md).

The documentation revision does not establish that the pipeline runs successfully, that its data is valid, or that the project is ready for publication.
