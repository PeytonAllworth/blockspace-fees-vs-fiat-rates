"""Descriptive time-series charts, with labeled units and no dual axes."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import CHART_DPI, CHART_FIGSIZE
from ..utils.paths import get_chart_path
from ..features.transform import RATES


def _save(fig, name):
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(get_chart_path(f"{name}.{ext}"), dpi=CHART_DPI)
    plt.close(fig)


def generate_all_charts(weekly, rolling, lags):
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=CHART_FIGSIZE)
    axes[0].plot(weekly.index, weekly.total_fees_btc, color="tab:blue")
    axes[0].set_ylabel("Total fees (BTC/week)")
    axes[0].set_title("Observed on-chain fee revenue and effective federal funds rate")
    axes[1].plot(weekly.index, weekly.effr, color="tab:orange")
    axes[1].set_ylabel("EFFR (%)")
    axes[1].set_xlabel("Week ending Sunday (UTC)")
    _save(fig, "fee_revenue_and_effr")

    for rate in RATES:
        fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
        for window, data in rolling.items():
            ax.plot(data.index, data[f"corr_{rate}"], label=f"{window} weeks")
        ax.axhline(0, color="black", lw=.6)
        ax.set_ylim(-1.05, 1.05)
        ax.set_ylabel("Pearson correlation")
        ax.set_title(f"Weekly changes: log(1 + BTC fee total) vs {rate.upper()} changes")
        ax.legend()
        _save(fig, f"weekly_rolling_{rate}")

    fig, ax = plt.subplots(figsize=CHART_FIGSIZE)
    for rate in RATES:
        ax.plot(lags.lag_weeks, lags[f"corr_{rate}"], label=rate.upper())
    ax.axhline(0, color="black", lw=.6)
    ax.axvline(0, color="gray", lw=.6)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xlabel("Calendar-week lag (positive = rate change earlier)")
    ax.set_ylabel("Pearson correlation")
    ax.set_title("Exploratory lag scan of weekly changes (not causality)")
    ax.legend()
    _save(fig, "weekly_lag_scan")
