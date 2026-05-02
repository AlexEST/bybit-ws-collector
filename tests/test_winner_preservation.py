from __future__ import annotations

import pandas as pd

from src.reports.winner_preservation import build_winner_preservation_report


def test_winner_preservation_uses_top10_winner_bucket() -> None:
    trade_compare = pd.DataFrame(
        {
            "baseline_trade_id": [1, 2, 3, 4, 5],
            "side": ["long", "long", "short", "short", "long"],
            "entry_time_baseline": [
                "2024-01-01 00:00:00+00:00",
                "2024-01-02 00:00:00+00:00",
                "2024-01-03 00:00:00+00:00",
                "2024-01-04 00:00:00+00:00",
                "2024-01-05 00:00:00+00:00",
            ],
            "baseline_net_pnl": [100.0, 80.0, 10.0, -20.0, -30.0],
            "defensive_net_pnl": [90.0, 70.0, 12.0, -10.0, -35.0],
            "delta_net_pnl": [-10.0, -10.0, 2.0, 10.0, -5.0],
            "baseline_mfe_r": [2.0, 6.0, 1.0, 0.5, 0.2],
            "defensive_mfe_r": [1.8, 5.5, 1.1, 0.6, 0.1],
            "baseline_bars_held": [10, 15, 4, 6, 7],
            "defensive_bars_held": [8, 12, 5, 7, 6],
            "baseline_exit_reason": ["atr_stop"] * 5,
            "defensive_exit_reason": ["atr_stop"] * 5,
        }
    )

    report, summary = build_winner_preservation_report(trade_compare)

    assert len(report) >= 2
    assert summary["top10_winners_count"] == 1
    assert summary["pnl_lost_on_top10pct_winners"] == 10.0
