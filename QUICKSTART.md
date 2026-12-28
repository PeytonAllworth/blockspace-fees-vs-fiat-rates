# Running the legacy prototype

The original pipeline is retained for exploration. Its external dependencies and outputs have not been revalidated. Review [CRITIQUE.md](CRITIQUE.md) before interpreting any results.

## Setup

Clone the repository and use Python 3.11 or later:

```bash
git clone https://github.com/PeytonAllworth/blockspace-fees-vs-fiat-rates.git
cd blockspace-fees-vs-fiat-rates
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

On Windows, activate the environment with `.venv\Scripts\activate` using the appropriate shell.

## Data and outputs

The existing code requests public Bitcoin and macroeconomic data. It attempts a live fetch first, falls back to cached data if available (including stale cache with a warning), and fails if neither is available. The current fetch implementation does not fall back to synthetic seed data.

The pipeline attempts to save processed data, charts and a report, subject to successful execution and the configuration in `config.py`. Inspect logs and source provenance. In particular, the legacy fee series is mislabeled; do not treat generated charts as research findings.

## Revised research workflow

The next iteration starts with a separate, small validated block-level extraction rather than relying on the historical prototype. See [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md) and [TODO_FOR_PEYTON.md](TODO_FOR_PEYTON.md).
