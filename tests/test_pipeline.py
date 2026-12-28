"""Offline tests with synthetic fixtures only; never treated as market data."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.data.bitcoin import parse_chart
from src.data.macro import parse_fred
from src.features.transform import (
    RATES, merge_and_harmonize, engineer_features, compute_rolling_correlations,
    compute_lag_correlations, conditional_associations, _ols_hac,
)
from src.plots.charts import generate_all_charts
from run import generate_report, main


def inputs():
    dates = pd.date_range("2023-01-02", periods=7*90, freq="D", tz="UTC", name="date")
    rng = np.random.default_rng(29)
    bitcoin = pd.DataFrame({"total_fees_btc": rng.uniform(1, 3, len(dates)),
                            "btc_price_usd": 10000*np.exp(np.cumsum(rng.normal(0,.02,len(dates))))}, index=dates)
    business = dates[dates.dayofweek < 5]
    macro = pd.DataFrame({rate: 4+np.cumsum(rng.normal(0,.02,len(business))) for rate in RATES}, index=business)
    return bitcoin, macro


class TestPipeline(unittest.TestCase):
    def test_chart_parser_preserves_units_and_rejects_duplicates(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "chart.json"
            values = [{"x": 1672531200, "y": 1.5}, {"x": 1672617600, "y": 2.25}]
            p.write_text(json.dumps({"values": values, "sampled": False}))
            result = parse_chart(p, "total_fees_btc")
            self.assertEqual(result.iloc[0, 0], 1.5)
            self.assertEqual(str(result.index.tz), "UTC")
            p.write_text(json.dumps({"values": values + [values[0]]}))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                parse_chart(p, "total_fees_btc")
            p.write_text(json.dumps({"values": values, "sampled": True}))
            with self.assertRaisesRegex(ValueError, "sampled"):
                parse_chart(p, "total_fees_btc")

    def test_fred_missing_observation(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "macro.csv"
            p.write_text("observation_date,EFFR\n2023-01-02,4.5\n2023-01-03,.\n")
            data = parse_fred(p, "effr")
            self.assertEqual(data.iloc[0,0], 4.5)
            self.assertTrue(pd.isna(data.iloc[1,0]))

    def test_missing_days_and_no_macro_fill(self):
        bitcoin, macro = inputs()
        first = bitcoin.index[0]
        bitcoin.loc[first + pd.Timedelta(days=1), "total_fees_btc"] = np.nan
        daily = merge_and_harmonize(bitcoin, macro)
        self.assertTrue(pd.isna(daily.loc[first+pd.Timedelta(days=5), "effr"]))
        weekly = engineer_features(daily)
        self.assertTrue(pd.isna(weekly.iloc[0].total_fees_btc))
        self.assertTrue(pd.isna(weekly.iloc[1].fee_log_change))
        self.assertAlmostEqual(weekly.iloc[1].total_fees_btc, bitcoin.iloc[7:14].total_fees_btc.sum())
        self.assertAlmostEqual(weekly.iloc[1].effr_change_bp,
                               100*(macro.iloc[9].effr-macro.iloc[4].effr))
        self.assertEqual(weekly.iloc[0].fee_days, 6)

    def test_lag_sign_and_constant_rate(self):
        idx = pd.date_range("2020-01-05", periods=100, freq="W-SUN", tz="UTC")
        rng = np.random.default_rng(42)
        x = pd.Series(rng.normal(size=len(idx)), index=idx)
        weekly = pd.DataFrame({"fee_log_change": x.shift(2)}, index=idx)
        for rate in RATES:
            weekly[f"{rate}_change_bp"] = x if rate == "effr" else 0.0
        lags = compute_lag_correlations(weekly)
        peak = lags.loc[lags.corr_effr.idxmax()]
        self.assertEqual(peak.lag_weeks, 2)
        self.assertTrue(lags.corr_sofr.isna().all())

    def test_coefficients_and_undefined_regressions(self):
        x = np.arange(1., 61.)
        beta, se = _ols_hac(2+3*x, np.column_stack([np.ones(len(x)), x]), 4)
        np.testing.assert_allclose(beta, [2,3], atol=1e-9)
        self.assertTrue(np.isfinite(se).all())
        with self.assertRaisesRegex(ValueError, "Rank"):
            _ols_hac(x, np.column_stack([np.ones(len(x)), np.ones(len(x))]), 4)
        bitcoin, macro = inputs()
        macro["sofr"] = 5
        weekly = engineer_features(merge_and_harmonize(bitcoin, macro))
        results = conditional_associations(weekly)
        self.assertEqual(len(results), 8)
        self.assertTrue((results.loc[results.rate == "sofr", "status"] == "rank deficient").all())
        self.assertTrue(results.loc[results.rate == "effr", "coefficient_per_10bp"].notna().all())
        self.assertEqual(results.loc[results.rate == "effr", "n"].nunique(), 1)

    def test_full_offline_run(self):
        bitcoin, macro = inputs()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with patch("run.fetch_bitcoin_data", return_value=(bitcoin, {"total_fees_btc":"fixture"})), \
                 patch("run.fetch_macro_data", return_value=(macro, {"effr":"fixture"})), \
                 patch("run.get_processed_path", side_effect=lambda n: root/n), \
                 patch("run.get_csv_path", side_effect=lambda n: root/n), \
                 patch("run.ROOT", root), \
                 patch("src.plots.charts.get_chart_path", side_effect=lambda n: root/n):
                main()
            self.assertTrue((root/"weekly_panel.csv").exists())
            self.assertTrue((root/"conditional_associations.csv").exists())
            self.assertTrue((root/"fee_revenue_and_effr.png").exists())
            report = (root/"report.md").read_text()
            self.assertIn("not validated causal findings", report)
            self.assertIn("BTC/week", (root/"fee_revenue_and_effr.svg").read_text())
            self.assertNotIn("liquidity cost decouples", report)


if __name__ == "__main__":
    unittest.main()
