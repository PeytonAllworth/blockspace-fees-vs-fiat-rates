# Project status

**Exploratory prototype, not validated empirical research.**

## Implemented

- Corrected the legacy fee definition: the public-data baseline uses BTC-denominated total transaction fee revenue, not average fees or sat/vB.
- Replaced the unqualified level correlations and standardized divergence index with calendar-aligned weekly changes, explicit sample counts, rolling and lagged correlations, and sensitivity regressions with BTC returns and lagged fee changes.
- Replaced predetermined report conclusions with computed descriptive statistics, conditional coefficients, HAC standard errors and limitations.
- Added a Bitcoin Core block-sample extractor with explicit base-unit handling, chain continuity checks and atomic CSV output.
- Added offline tests for source parsing, missing observations, lag direction, conditional regressions, mocked RPC responses, and the complete local reporting workflow.

## Still needed

- Run the revised pipeline against its live public API endpoints and check source coverage, timestamps and units.
- Run the extractor against a synced mainnet node and compare a sample with an independent explorer.
- Define and validate a complete historical block dataset with a fee-rate statistic at the intended aggregation frequency.
- Test robustness, the role of Bitcoin-specific confounders, and assumptions about monetary transmission.

Offline tests verify implementation behavior using synthetic fixtures; they do not establish empirical findings. No causal claim or publication-ready result is made.
