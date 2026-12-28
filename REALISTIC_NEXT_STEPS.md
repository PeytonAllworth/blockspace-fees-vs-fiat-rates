# Practical next steps

This is an exploratory research project. The immediate priority is a small, independently reproducible study, not a large data collection effort or a publication commitment.

## Start with a narrow sample

- Run and validate the corrected BTC-denominated fee revenue baseline, then inspect source definitions. See [CRITIQUE.md](CRITIQUE.md).
- Identify a small consecutive range of confirmed blocks and retrieve their statistics with `extract_blocks.py` using Bitcoin Core.
- Compare fee rates, fees, weights and subsidy against a second source.
- Document missing values and the distinction between daily totals, average fees, and fee rates.

## Choose infrastructure based on the research question

A local Bitcoin Core node with the needed historical data is a useful starting point. A public block explorer can support initial spot checks; verify its units, coverage and methodology before relying on it. Historical mempool data requires a separate archive or prospective collection.

Storage requirements, initial synchronization time and API availability depend on the setup and should be checked before committing resources. Paid services are not required for the initial block-level experiment.

## Seek focused feedback

Once the first extraction and data dictionary are available, feedback on metric definitions, aggregation and methodology would be useful. Public documentation, existing open-source tools, and specific technical questions are good starting points. This project does not assume access to another organization's infrastructure, datasets, or support.

The current milestones and completion criteria are in [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md).
