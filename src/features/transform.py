"""Calendar-aware weekly exploratory analysis of fee revenue and rates.

No series is forward-filled, no significance claim is made, and the
conditional regressions are not causal identification strategies.
"""

import numpy as np
import pandas as pd
from config import ROLLING_WINDOWS, MAX_LAG, MIN_REGRESSION_WEEKS, HAC_LAGS

RATES = ("effr", "sofr", "ust2y", "ust10y")
FEE_CHANGE = "fee_log_change"


def merge_and_harmonize(bitcoin: pd.DataFrame, macro: pd.DataFrame) -> pd.DataFrame:
    for frame in (bitcoin, macro):
        if frame.index.has_duplicates or frame.index.tz is None:
            raise ValueError("Expected unique UTC observation dates")
    start = bitcoin["total_fees_btc"].first_valid_index()
    end = bitcoin["total_fees_btc"].last_valid_index()
    if start is None or end is None:
        raise ValueError("No fee data")
    dates = pd.date_range(start.normalize(), end.normalize(), freq="D", tz="UTC", name="date")
    daily = bitcoin.join(macro, how="outer").reindex(dates)
    daily["implied_total_fees_usd"] = daily["total_fees_btc"] * daily["btc_price_usd"]
    return daily


def engineer_features(daily: pd.DataFrame) -> pd.DataFrame:
    # Calendar weeks ending Sunday. Require seven fee observations, so partial
    # weeks and sampled/missing days cannot masquerade as low fee revenue.
    weekly = pd.DataFrame(index=daily.resample("W-SUN").size().index)
    for col in ("total_fees_btc", "implied_total_fees_usd"):
        weekly[col] = daily[col].resample("W-SUN").sum(min_count=7)
    weekly["fee_days"] = daily["total_fees_btc"].resample("W-SUN").count()
    # Sunday's reported price, not the last available price if Sunday is missing.
    weekly["btc_price_usd"] = daily["btc_price_usd"].reindex(weekly.index)
    weekly[FEE_CHANGE] = np.log1p(weekly["total_fees_btc"]).diff()
    weekly["btc_log_return"] = np.log(weekly["btc_price_usd"]).diff()
    for rate in RATES:
        series = daily[rate].resample("W-SUN")
        weekly[rate] = series.last().where(series.count() >= 3)
        weekly[f"{rate}_observations"] = series.count()
        weekly[f"{rate}_change_bp"] = weekly[rate].diff() * 100
    return weekly


def compute_rolling_correlations(weekly: pd.DataFrame) -> dict[int, pd.DataFrame]:
    results = {}
    for window in ROLLING_WINDOWS:
        frame = pd.DataFrame(index=weekly.index)
        for rate in RATES:
            x, y = weekly[FEE_CHANGE], weekly[f"{rate}_change_bp"]
            corr = x.rolling(window, min_periods=window).corr(y)
            varying = (x.rolling(window).std() > 0) & (y.rolling(window).std() > 0)
            frame[f"corr_{rate}"] = corr.where(varying)
        results[window] = frame.replace([np.inf, -np.inf], np.nan).clip(-1, 1)
    return results


def compute_lag_correlations(weekly: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for lag in range(-MAX_LAG, MAX_LAG + 1):
        row = {"lag_weeks": lag}
        for rate in RATES:
            pair = pd.concat([weekly[FEE_CHANGE], weekly[f"{rate}_change_bp"].shift(lag)], axis=1).dropna()
            row[f"n_{rate}"] = len(pair)
            # Constant rates (e.g., policy rates between changes) are undefined.
            row[f"corr_{rate}"] = (pair.iloc[:, 0].corr(pair.iloc[:, 1])
                                   if len(pair) >= MIN_REGRESSION_WEEKS
                                   and pair.iloc[:, 0].std() > 0 and pair.iloc[:, 1].std() > 0 else np.nan)
        rows.append(row)
    return pd.DataFrame(rows)


def _longest_complete_run(frame: pd.DataFrame) -> pd.DataFrame:
    # HAC uses consecutive equal-length periods, not compressed missing weeks.
    valid = frame.notna().all(axis=1) & np.isfinite(frame).all(axis=1)
    runs = valid.ne(valid.shift()).cumsum()
    complete = frame.loc[valid]
    if complete.empty:
        return complete
    groups = [group for _, group in complete.groupby(runs[valid], sort=False)]
    return max(groups, key=len)


def _ols_hac(y: np.ndarray, x: np.ndarray, lags: int) -> tuple[np.ndarray, np.ndarray]:
    """OLS with Bartlett/Newey-West covariance; asymptotic standard errors."""
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != x.shape[1]:
        raise ValueError("Rank-deficient regression")
    n, k = x.shape
    resid = y - x @ beta
    scores = x * resid[:, None]
    meat = scores.T @ scores
    for lag in range(1, min(lags, n - 1) + 1):
        cross = scores[lag:].T @ scores[:-lag]
        meat += (1 - lag / (lags + 1)) * (cross + cross.T)
    bread = np.linalg.inv(x.T @ x)
    covariance = (n / (n - k)) * bread @ meat @ bread
    return beta, np.sqrt(np.maximum(np.diag(covariance), 0))


def conditional_associations(weekly: pd.DataFrame) -> pd.DataFrame:
    """One rate at a time. Compare unadjusted and conditional on same sample.

    BTC return is a possible mediator, not an exogenous confounder; the
    adjusted result is a sensitivity check, not an estimate of policy effects.
    """
    rows = []
    for rate in RATES:
        pair = pd.DataFrame({
            "fee_change": weekly[FEE_CHANGE],
            "rate_change_10bp": weekly[f"{rate}_change_bp"] / 10,
            "btc_return": weekly["btc_log_return"],
            "lag_fee_change": weekly[FEE_CHANGE].shift(1),
        })
        sample = _longest_complete_run(pair)
        n = len(sample)
        for model, predictors in (
            ("unadjusted", ["rate_change_10bp"]),
            ("conditional", ["rate_change_10bp", "btc_return", "lag_fee_change"]),
        ):
            row = {"rate": rate, "model": model, "n": n,
                   "start": sample.index.min() if n else None,
                   "end": sample.index.max() if n else None,
                   "coefficient_per_10bp": np.nan, "hac_se": np.nan, "status": "insufficient data"}
            if n >= MIN_REGRESSION_WEEKS:
                x = np.column_stack([np.ones(n), sample[predictors].to_numpy()])
                try:
                    beta, se = _ols_hac(sample["fee_change"].to_numpy(), x, HAC_LAGS)
                    row.update(coefficient_per_10bp=beta[1], hac_se=se[1], status="exploratory")
                except (ValueError, np.linalg.LinAlgError):
                    row["status"] = "rank deficient"
            rows.append(row)
    return pd.DataFrame(rows)
