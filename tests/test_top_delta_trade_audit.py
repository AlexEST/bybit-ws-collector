from __future__ import annotations

import pandas as pd

from src.reports.top_delta_trade_audit import build_top_delta_trade_audit


def test_top_delta_trade_audit_handles_missing_fallback_metadata() -> None:
    stop_diff = pd.DataFrame(
        {
            "trade_id": [1, 2, 3],
            "side": ["long", "short", "long"],
            "entry_time": [
                "2024-01-01 00:00:00+00:00",
                "2024-01-02 00:00:00+00:00",
                "2024-01-03 00:00:00+00:00",
            ],
            "last_exit_time": [
                "2024-01-01 08:00:00+00:00",
                "2024-01-02 08:00:00+00:00",
                "2024-01-03 08:00:00+00:00",
            ],
            "mark_exit_time": [
                "2024-01-01 04:00:00+00:00",
                "2024-01-02 12:00:00+00:00",
                "2024-01-03 08:00:00+00:00",
            ],
            "last_net_pnl": [10.0, -20.0, 5.0],
            "mark_net_pnl": [12.0, -15.0, 0.0],
            "delta_pnl": [2.0, 5.0, -5.0],
            "last_exit_reason": ["atr_stop", "atr_stop", "end_of_test"],
            "mark_exit_reason": ["atr_stop", "atr_stop", "end_of_test"],
            "bars_held_last": [2, 2, 2],
            "bars_held_mark": [1, 3, 2],
        }
    )

    report, summary = build_top_delta_trade_audit(stop_diff, top=2)

    assert not report.empty
    assert "had_fallback_bars" in report.columns
    assert "fallback_bars_count" in report.columns
    assert summary["trades"] == 3
