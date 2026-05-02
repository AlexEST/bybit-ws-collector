from __future__ import annotations

from src.reports.candidate_decision import DECISION_RESEARCH_ONLY, build_candidate_decision


def test_candidate_decision_returns_research_only_if_inputs_missing() -> None:
    decision = build_candidate_decision(
        baseline_metrics={"cagr": 0.1, "sharpe": 1.0, "max_drawdown": -0.2, "total_return": 0.3},
        mark_metrics={"total_return": 0.2},
        liquidation_touches=None,
        execution_stress=None,
        slippage_breakeven=None,
    )
    assert decision["status"] == DECISION_RESEARCH_ONLY
