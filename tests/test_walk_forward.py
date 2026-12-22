from __future__ import annotations

import pandas as pd
import pytest

from src.backtest.engine import BacktestResult
from src.research.walk_forward import generate_walk_forward_windows, stitch_oos_results


def test_generate_walk_forward_windows_rolling() -> None:
    windows = generate_walk_forward_windows(
        start="2020-01-01 00:00:00+00:00",
        end_exclusive="2021-01-01 00:00:00+00:00",
        train_months=6,
        test_months=3,
        anchored=False,
    )

    assert len(windows) == 2
    assert windows[0]["train_start"] == pd.Timestamp("2020-01-01 00:00:00+00:00")
    assert windows[0]["test_start"] == pd.Timestamp("2020-07-01 00:00:00+00:00")
    assert windows[1]["train_start"] == pd.Timestamp("2020-04-01 00:00:00+00:00")


def test_stitch_oos_results_scales_future_windows() -> None:
    result_a = BacktestResult(
        signals=pd.DataFrame(),
        equity_curve=pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    ["2024-01-01 00:00:00+00:00", "2024-01-01 04:00:00+00:00"]
                ),
                "equity": [100.0, 110.0],
                "cash": [100.0, 110.0],
                "exposure_notional": [0.0, 0.0],
            }
        ),
        trades=pd.DataFrame({"net_pnl": [10.0], "return_pct": [0.1], "quantity": [1.0]}),
        funding_ledger=pd.DataFrame(),
        metrics={"initial_equity": 100.0},
    )
    result_b = BacktestResult(
        signals=pd.DataFrame(),
        equity_curve=pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    ["2024-02-01 00:00:00+00:00", "2024-02-01 04:00:00+00:00"]
                ),
                "equity": [100.0, 110.0],
                "cash": [100.0, 110.0],
                "exposure_notional": [0.0, 0.0],
            }
        ),
        trades=pd.DataFrame({"net_pnl": [10.0], "return_pct": [0.1], "quantity": [1.0]}),
        funding_ledger=pd.DataFrame(),
        metrics={"initial_equity": 100.0},
    )

    combined_curve, combined_trades = stitch_oos_results(
        [("window_001", result_a), ("window_002", result_b)],
        initial_equity=100.0,
    )

    assert [round(value, 10) for value in combined_curve["equity"].tolist()] == [100.0, 110.0, 110.0, 121.0]
    assert [round(value, 10) for value in combined_trades["net_pnl"].tolist()] == [10.0, 11.0]


def test_stitch_oos_results_rejects_overlapping_windows() -> None:
    def flat_result(start: str) -> BacktestResult:
        timestamps = pd.date_range(start, periods=3, freq="4h", tz="UTC")
        curve = pd.DataFrame({"timestamp": timestamps, "equity": 100.0, "cash": 100.0, "exposure_notional": 0.0})
        return BacktestResult(
            signals=pd.DataFrame(),
            equity_curve=curve,
            trades=pd.DataFrame(),
            funding_ledger=pd.DataFrame(),
            metrics={"initial_equity": 100.0},
        )

    with pytest.raises(ValueError, match="window_002 overlaps"):
        stitch_oos_results(
            [("window_001", flat_result("2024-01-01 00:00")), ("window_002", flat_result("2024-01-01 08:00"))],
            initial_equity=100.0,
        )
