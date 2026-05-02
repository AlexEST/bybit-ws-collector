from __future__ import annotations

import pandas as pd
import pytest

from src.reports.hyro_window_length_report import build_window_length_summary


def test_window_length_report_groups_by_window_months() -> None:
    frame = pd.DataFrame(
        [
            {
                "window_months": 6,
                "risk_per_trade_pct": 0.5,
                "phase1_pass_rate": 0.1,
                "phase2_pass_rate": 0.0,
                "full_two_step_pass_rate": 0.0,
                "rule_breach_rate": 0.02,
                "target_not_reached_rate": 0.9,
                "median_days_to_phase1": 50,
                "median_days_to_phase2": pd.NA,
            },
            {
                "window_months": 6,
                "risk_per_trade_pct": 0.5,
                "phase1_pass_rate": 0.2,
                "phase2_pass_rate": 0.1,
                "full_two_step_pass_rate": 0.05,
                "rule_breach_rate": 0.03,
                "target_not_reached_rate": 0.8,
                "median_days_to_phase1": 45,
                "median_days_to_phase2": 80,
            },
        ]
    )
    summary = build_window_length_summary(frame)
    assert len(summary) == 1
    assert summary.iloc[0]["window_months"] == 6
    assert summary.iloc[0]["mean_phase1_pass_rate"] == pytest.approx(0.15)
