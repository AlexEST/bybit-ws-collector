from __future__ import annotations

from src.backtest.risk import RiskConfig, break_even_stop_price, compute_position_scale, evaluate_entry_risk, should_arm_break_even


def test_compute_position_scale_reduces_size_in_high_volatility() -> None:
    risk = RiskConfig(volatility_target_atr_pct=0.02)
    assert compute_position_scale(0.04, risk) == 0.5


def test_evaluate_entry_risk_blocks_high_atr_and_cooldown() -> None:
    risk = RiskConfig(max_atr_pct=0.03, cooldown_bars_after_loss=4)
    decision = evaluate_entry_risk(
        atr_pct=0.05,
        latest_funding_rate=0.0,
        cooldown_bars_remaining=2,
        risk=risk,
    )

    assert not decision.allowed
    assert "cooldown_after_loss" in decision.reasons
    assert "atr_pct_above_limit" in decision.reasons


def test_evaluate_entry_risk_blocks_when_vol_target_scale_below_minimum() -> None:
    risk = RiskConfig(volatility_target_atr_pct=0.02, min_trade_scale=0.6)
    decision = evaluate_entry_risk(
        atr_pct=0.04,
        latest_funding_rate=0.0,
        cooldown_bars_remaining=0,
        risk=risk,
    )

    assert not decision.allowed
    assert decision.scale_factor == 0.5
    assert "vol_target_below_min_scale" in decision.reasons


def test_should_arm_break_even_for_short_after_favorable_excursion() -> None:
    armed = should_arm_break_even(
        side=-1,
        entry_price=100.0,
        initial_stop=110.0,
        max_seen_high=101.0,
        min_seen_low=89.0,
        bars_since_entry=2,
        risk=RiskConfig(
            breakeven_enabled=True,
            breakeven_apply_to_long=False,
            breakeven_apply_to_short=True,
            breakeven_trigger_mfe_r=1.0,
            breakeven_min_bars_before_activation=1,
        ),
        break_even_after_mfe_pct=None,
        break_even_apply_to="short_only",
    )

    assert armed


def test_should_not_arm_break_even_when_side_is_excluded() -> None:
    armed = should_arm_break_even(
        side=1,
        entry_price=100.0,
        initial_stop=90.0,
        max_seen_high=103.0,
        min_seen_low=99.0,
        bars_since_entry=2,
        risk=RiskConfig(
            breakeven_enabled=True,
            breakeven_apply_to_long=False,
            breakeven_apply_to_short=True,
            breakeven_trigger_mfe_r=1.0,
        ),
        break_even_after_mfe_pct=None,
        break_even_apply_to="short_only",
    )

    assert not armed


def test_break_even_stop_price_can_lock_partial_profit_in_r_units() -> None:
    stop_price = break_even_stop_price(
        side=-1,
        entry_price=100.0,
        initial_stop=110.0,
        risk=RiskConfig(
            breakeven_enabled=True,
            breakeven_lock_profit_r=0.25,
        ),
    )

    assert stop_price == 97.5
