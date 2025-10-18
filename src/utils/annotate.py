"""Bitcoin event annotations for charts."""

import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict

from config import BITCOIN_EVENTS, FOMC_MEETINGS


def add_bitcoin_events(ax: plt.Axes, events: Dict[str, str] = None, y_position: float = 0.95):
    """
    Add vertical lines and labels for Bitcoin events.
    
    Args:
        ax: Matplotlib axes
        events: Dictionary of date strings to labels (defaults to BITCOIN_EVENTS)
        y_position: Relative y-position for labels (0-1)
    """
    if events is None:
        events = BITCOIN_EVENTS
    
    for date_str, label in events.items():
        date = pd.to_datetime(date_str)
        ax.axvline(date, color='gray', linestyle='--', alpha=0.5, linewidth=1, zorder=1)
        ax.text(
            date, y_position, f' {label}',
            transform=ax.get_xaxis_transform(),
            rotation=90,
            verticalalignment='top',
            fontsize=8,
            alpha=0.7,
            zorder=2
        )


def add_fomc_meetings(ax: plt.Axes, y_position: float = 0.90):
    """
    Add FOMC meeting markers (if configured).
    
    Args:
        ax: Matplotlib axes
        y_position: Relative y-position for labels (0-1)
    """
    if not FOMC_MEETINGS:
        return
    
    for date_str, label in FOMC_MEETINGS.items():
        date = pd.to_datetime(date_str)
        ax.axvline(date, color='red', linestyle=':', alpha=0.3, linewidth=0.8, zorder=1)
        ax.text(
            date, y_position, f' {label}',
            transform=ax.get_xaxis_transform(),
            rotation=90,
            verticalalignment='top',
            fontsize=7,
            color='red',
            alpha=0.5,
            zorder=2
        )

