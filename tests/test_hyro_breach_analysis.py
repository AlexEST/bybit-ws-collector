from __future__ import annotations

import pandas as pd

from src.reports.hyro_breach_analysis import run_breach_analysis


def test_breach_analysis_identifies_target_not_reached_dominance(tmp_path) -> None:
    sweep = pd.DataFrame(
        [
            {
                "combo_id": "c1",
                "windows_tested": 10,
                "target_not_reached_rate": 0.9,
                "daily_dd_breach_rate": 0.05,
                "max_loss_breach_rate": 0.0,
                "position_risk_breach_rate": 0.0,
                "stop_loss_violation_rate": 0.0,
                "risk_per_trade_pct": 0.75,
                "signal_timeframe": "4h",
            }
        ]
    )
    sweep.to_csv(tmp_path / "sweep_results.csv", index=False)
    run_breach_analysis(tmp_path)
    out = pd.read_csv(tmp_path / "breach_analysis.csv")
    assert (out["breach_reason"] == "target_not_reached").any()
