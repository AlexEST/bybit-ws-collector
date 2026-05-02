from __future__ import annotations

import pandas as pd

from src.reports.hyro_candidate_decision import STATUS_RESEARCH_ONLY, build_hyro_candidate_decision


def test_candidate_decision_research_only_when_full_pass_rate_zero() -> None:
    sweep = pd.DataFrame(
        [
            {
                "combo_id": "c1",
                "full_two_step_pass_rate": 0.0,
                "phase1_pass_rate": 0.1,
                "rule_breach_rate": 0.01,
                "daily_dd_breach_rate": 0.0,
                "max_loss_breach_rate": 0.0,
                "median_max_daily_dd_usage_pct": 0.4,
                "median_max_loss_usage_pct": 0.3,
                "slippage_bps": 10.0,
            }
        ]
    )
    decision = build_hyro_candidate_decision(summary={}, breaches=None, stress=None, sweep=sweep)
    assert decision["status"] == STATUS_RESEARCH_ONLY
    assert decision["recommended_action"] == "do_not_buy_challenge"
