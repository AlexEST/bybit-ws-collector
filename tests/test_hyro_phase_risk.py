from __future__ import annotations

from src.challenge.hyro_phase_risk import compute_phase_risk_decision


def test_phase_aware_risk_reduces_near_target() -> None:
    cfg = {
        "enabled": True,
        "phase1": {
            "reduce_risk_after_counted_profit_pct_of_target_50": 0.75,
            "reduce_risk_after_counted_profit_pct_of_target_80": 0.50,
            "reduce_risk_after_counted_profit_pct_of_target_95": 0.25,
        },
    }
    decision = compute_phase_risk_decision(
        phase_name="phase1",
        counted_profit_pct_target=0.9,
        daily_dd_usage_pct=0.1,
        config=cfg,
    )
    assert decision.risk_multiplier == 0.5
    assert decision.block_new_entries is False


def test_phase_aware_risk_blocks_entries_after_dd_threshold() -> None:
    cfg = {
        "enabled": True,
        "phase1": {},
        "after_daily_dd_usage_pct_70": {"block_new_entries": True},
    }
    decision = compute_phase_risk_decision(
        phase_name="phase1",
        counted_profit_pct_target=0.1,
        daily_dd_usage_pct=0.75,
        config=cfg,
    )
    assert decision.block_new_entries is True
