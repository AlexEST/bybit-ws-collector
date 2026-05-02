from __future__ import annotations

import pandas as pd

from src.research_intraday.metrics import compute_intraday_metrics


def test_days_to_target_is_calculated() -> None:
    equity = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                ["2024-01-01 00:00:00+00:00", "2024-01-02 00:00:00+00:00", "2024-01-03 00:00:00+00:00"],
                utc=True,
            ),
            "equity": [5000.0, 5400.0, 5550.0],
        }
    )
    trades = pd.DataFrame(
        [
            {"side": "long", "net_pnl": 400.0, "gross_pnl": 420.0, "fees": 20.0, "realized_rr": 1.2, "bars_held": 3, "exit_time": pd.Timestamp("2024-01-03 00:00:00+00:00")},
        ]
    )
    daily = pd.DataFrame({"date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"]), "daily_drawdown_pct": [0.0, 1.0, 1.5]})
    metrics = compute_intraday_metrics(trades=trades, equity=equity, daily_metrics=daily, initial_equity=5000.0, target_profit_pct=10.0)
    assert metrics["target_reached"] is True
    assert metrics["days_to_reach_10pct_profit_target"] == 3
