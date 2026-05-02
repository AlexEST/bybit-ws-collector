from __future__ import annotations

import pandas as pd

from src.backtest.metrics import compute_metrics


def test_metrics_compute_total_return_and_trade_stats() -> None:
    equity_curve = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2024-01-01 00:00:00", "2024-01-01 04:00:00", "2024-01-01 08:00:00"],
                utc=True,
            ),
            "equity": [100.0, 110.0, 105.0],
            "cash": [100.0, 100.0, 105.0],
            "exposure_notional": [0.0, 100.0, 0.0],
        }
    )
    trades = pd.DataFrame(
        {
            "net_pnl": [5.0, -2.0],
            "return_pct": [0.05, -0.02],
        }
    )

    metrics = compute_metrics(equity_curve=equity_curve, trades=trades, timeframe="4h")

    assert round(metrics["total_return"], 4) == 0.05
    assert metrics["trades"] == 2.0
    assert metrics["win_rate"] == 0.5
