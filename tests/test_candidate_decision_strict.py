from __future__ import annotations

import pandas as pd

from src.reports.candidate_decision import (
    DECISION_PAPER_CANDIDATE,
    DECISION_PAPER_CANDIDATE_WITH_CAUTION,
    build_candidate_decision,
)


def _stress_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "config_name": ["baseline", "baseline", "baseline"],
            "fee_bps": [5.0, 5.0, 5.0],
            "slippage_bps": [0.0, 5.0, 10.0],
            "cagr": [0.12, 0.10, 0.08],
            "sharpe": [0.9, 0.8, 0.7],
            "max_drawdown": [-0.25, -0.30, -0.35],
            "profit_factor": [1.2, 1.15, 1.1],
        }
    )


def _breakeven_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "config_name": ["baseline"],
            "fee_bps": [5.0],
            "max_slippage_bps_with_positive_CAGR": [10.0],
        }
    )


def test_candidate_decision_strict_rule_blocks_full_paper_candidate_on_fallback() -> None:
    decision = build_candidate_decision(
        baseline_metrics={"cagr": 0.10, "sharpe": 0.7, "max_drawdown": -0.3, "total_return": 0.5},
        mark_metrics={"total_return": 0.45, "mark_fallback_bars": 5.0},
        liquidation_touches=0,
        execution_stress=_stress_frame(),
        slippage_breakeven=_breakeven_frame(),
        strict_mark_coverage_required=True,
    )

    assert decision["candidate_status_before_strict"] == DECISION_PAPER_CANDIDATE
    assert decision["candidate_status_after_strict"] == DECISION_PAPER_CANDIDATE_WITH_CAUTION
    assert decision["status"] == DECISION_PAPER_CANDIDATE_WITH_CAUTION


def test_candidate_decision_strict_rule_allows_paper_candidate_when_no_fallback() -> None:
    decision = build_candidate_decision(
        baseline_metrics={"cagr": 0.10, "sharpe": 0.7, "max_drawdown": -0.3, "total_return": 0.5},
        mark_metrics={"total_return": 0.45, "mark_fallback_bars": 0.0},
        liquidation_touches=0,
        execution_stress=_stress_frame(),
        slippage_breakeven=_breakeven_frame(),
        strict_mark_coverage_required=True,
    )

    assert decision["candidate_status_before_strict"] == DECISION_PAPER_CANDIDATE
    assert decision["candidate_status_after_strict"] == DECISION_PAPER_CANDIDATE
    assert decision["status"] == DECISION_PAPER_CANDIDATE
