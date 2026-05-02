from __future__ import annotations

import pandas as pd

from src.challenge.hyro_metrics import compute_profit_distribution
from tests.helpers_hyro import make_trades


def test_profit_distribution_caps_counted_profit_at_40pct_of_target() -> None:
    trades = make_trades(
        [
            {
                "trade_id": 1,
                "entry_time": "2024-01-01T00:00:00Z",
                "exit_time": "2024-01-01T02:00:00Z",
                "side": "long",
                "entry_price": 100.0,
                "entry_stop_initial": 95.0,
                "quantity": 10.0,
                "net_pnl": 300.0,
                "entry_notional": 1000.0,
            }
        ]
    )
    distribution = compute_profit_distribution(
        trades,
        phase="phase1",
        target_usdt=500.0,
        max_daily_contribution_pct=0.40,
        start_time=pd.Timestamp("2024-01-01T00:00:00Z"),
    )
    assert len(distribution) == 1
    assert distribution.iloc[0]["max_counted_profit"] == 200.0
    assert distribution.iloc[0]["counted_profit"] == 200.0
    assert distribution.iloc[0]["excess_profit_not_counted"] == 100.0
