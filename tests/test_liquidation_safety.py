from __future__ import annotations

import pandas as pd

from src.reports.liquidation_safety import build_liquidation_safety_report


def test_liquidation_safety_handles_empty_trades() -> None:
    report, summary, warnings = build_liquidation_safety_report(pd.DataFrame(), pd.DataFrame())

    assert report.empty
    assert summary["trades"] == 0
    assert warnings == []


def test_liquidation_safety_computes_effective_leverage() -> None:
    trades = pd.DataFrame(
        {
            "trade_id": [1],
            "entry_time": pd.to_datetime(["2024-01-01 00:00:00+00:00"]),
            "exit_time": pd.to_datetime(["2024-01-01 08:00:00+00:00"]),
            "side": ["long"],
            "entry_price": [100.0],
            "exit_price": [105.0],
            "quantity": [2.0],
            "entry_equity": [100.0],
            "entry_stop_initial": [90.0],
        }
    )
    signals = pd.DataFrame(
        {
            "open_time": pd.to_datetime(
                [
                    "2024-01-01 00:00:00+00:00",
                    "2024-01-01 04:00:00+00:00",
                    "2024-01-01 08:00:00+00:00",
                ]
            ),
            "high": [102.0, 106.0, 107.0],
            "low": [95.0, 99.0, 101.0],
        }
    )

    report, summary, _ = build_liquidation_safety_report(trades, signals)

    assert float(report.iloc[0]["effective_leverage"]) == 2.0
    assert float(report.iloc[0]["stop_distance_pct"]) == 10.0
    assert float(report.iloc[0]["worst_adverse_move_pct"]) == 5.0
    assert summary["max_effective_leverage"] == 2.0
