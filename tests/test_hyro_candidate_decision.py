from __future__ import annotations

import pandas as pd

from src.reports.hyro_candidate_decision import (
    STATUS_REJECTED,
    STATUS_RESEARCH_ONLY,
    build_hyro_candidate_decision,
)


def test_hyro_candidate_decision_rejects_high_breach_rate() -> None:
    decision = build_hyro_candidate_decision(
        summary={
            "full_two_step_pass_rate": 0.30,
            "rule_breach_rate": 0.25,
            "median_max_daily_dd_usage_pct": 0.4,
            "median_max_loss_usage_pct": 0.3,
        },
        breaches=pd.DataFrame({"rule": ["max_risk_per_position_breach"]}),
        stress=None,
    )
    assert decision["status"] == STATUS_REJECTED


def test_hyro_candidate_decision_research_only_when_missing_summary() -> None:
    decision = build_hyro_candidate_decision(summary={}, breaches=None, stress=None)
    assert decision["status"] == STATUS_RESEARCH_ONLY
