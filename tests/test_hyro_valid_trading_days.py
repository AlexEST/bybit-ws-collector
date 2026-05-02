from __future__ import annotations

import pandas as pd

from src.challenge.hyro_metrics import compute_valid_trading_days
from tests.helpers_hyro import make_rules, make_trades


def test_valid_trading_day_requires_notional_and_pnl_threshold() -> None:
    rules = make_rules()
    trades = make_trades(
        [
            {
                "trade_id": 1,
                "entry_time": "2024-01-01T00:00:00Z",
                "exit_time": "2024-01-01T04:00:00Z",
                "side": "long",
                "entry_price": 100.0,
                "entry_stop_initial": 95.0,
                "quantity": 2.0,
                "entry_notional": 200.0,
                "net_pnl": 20.0,
            },
            {
                "trade_id": 2,
                "entry_time": "2024-01-02T00:00:00Z",
                "exit_time": "2024-01-02T04:00:00Z",
                "side": "long",
                "entry_price": 100.0,
                "entry_stop_initial": 95.0,
                "quantity": 3.0,
                "entry_notional": 300.0,
                "net_pnl": 1.0,
            },
            {
                "trade_id": 3,
                "entry_time": "2024-01-03T00:00:00Z",
                "exit_time": "2024-01-03T04:00:00Z",
                "side": "long",
                "entry_price": 100.0,
                "entry_stop_initial": 95.0,
                "quantity": 3.0,
                "entry_notional": 300.0,
                "net_pnl": 5.0,
            },
        ]
    )
    valid = compute_valid_trading_days(
        trades,
        phase="phase1",
        rule=rules.min_trading_day,
        initial_balance=rules.initial_balance,
        start_time=pd.Timestamp("2024-01-01T00:00:00Z"),
    )
    assert bool(valid.loc[valid["trade_id"] == 1, "valid_day"].iloc[0]) is False
    assert bool(valid.loc[valid["trade_id"] == 2, "valid_day"].iloc[0]) is False
    assert bool(valid.loc[valid["trade_id"] == 3, "valid_day"].iloc[0]) is True
