from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskConfig:
    max_atr_pct: float | None = None
    volatility_target_atr_pct: float | None = None
    min_trade_scale: float = 0.0
    max_abs_funding_rate: float | None = None
    cooldown_bars_after_loss: int = 0
    breakeven_enabled: bool = False
    breakeven_apply_to_long: bool = True
    breakeven_apply_to_short: bool = True
    breakeven_trigger_mfe_r: float | None = None
    breakeven_lock_profit_r: float = 0.0
    breakeven_min_bars_before_activation: int = 0
    break_even_after_mfe_pct: float | None = None
    break_even_apply_to: str = "both"
    funding_percentile_lookback_events: int | None = None
    funding_percentile_min_observations: int = 30
    funding_block_long_above_pct: float | None = None
    funding_block_short_below_pct: float | None = None
    funding_block_long_below_pct: float | None = None
    funding_block_short_above_pct: float | None = None
    random_entry_block_probability: float | None = None
    random_entry_block_seed: int = 42


@dataclass(frozen=True)
class EntryRiskDecision:
    allowed: bool
    reasons: list[str]
    scale_factor: float


def compute_position_scale(atr_pct: float | None, risk: RiskConfig) -> float:
    if atr_pct is None or atr_pct <= 0.0 or risk.volatility_target_atr_pct is None:
        return 1.0
    return min(1.0, risk.volatility_target_atr_pct / atr_pct)


def should_arm_break_even(
    *,
    side: int,
    entry_price: float,
    initial_stop: float | None,
    max_seen_high: float | None,
    min_seen_low: float | None,
    bars_since_entry: int,
    risk: RiskConfig,
    break_even_after_mfe_pct: float | None,
    break_even_apply_to: str = "both",
) -> bool:
    if risk.breakeven_enabled:
        if initial_stop is None or entry_price <= 0.0:
            return False
        if side > 0 and not risk.breakeven_apply_to_long:
            return False
        if side < 0 and not risk.breakeven_apply_to_short:
            return False
        if bars_since_entry < risk.breakeven_min_bars_before_activation:
            return False

        initial_r = abs(entry_price - initial_stop)
        if initial_r <= 0.0:
            return False
        trigger_mfe_r = risk.breakeven_trigger_mfe_r
        if trigger_mfe_r is None or trigger_mfe_r <= 0.0:
            return False
        if side > 0:
            return max_seen_high is not None and (max_seen_high - entry_price) >= trigger_mfe_r * initial_r
        if side < 0:
            return min_seen_low is not None and (entry_price - min_seen_low) >= trigger_mfe_r * initial_r
        return False

    return should_arm_break_even_legacy(
        side=side,
        entry_price=entry_price,
        max_seen_high=max_seen_high,
        min_seen_low=min_seen_low,
        break_even_after_mfe_pct=break_even_after_mfe_pct,
        break_even_apply_to=break_even_apply_to,
    )


def should_arm_break_even_legacy(
    *,
    side: int,
    entry_price: float,
    max_seen_high: float | None,
    min_seen_low: float | None,
    break_even_after_mfe_pct: float | None,
    break_even_apply_to: str = "both",
) -> bool:
    if break_even_after_mfe_pct is None or break_even_after_mfe_pct <= 0.0 or entry_price <= 0.0:
        return False
    if break_even_apply_to == "long_only" and side < 0:
        return False
    if break_even_apply_to == "short_only" and side > 0:
        return False
    if side > 0:
        return max_seen_high is not None and max_seen_high >= entry_price * (1.0 + break_even_after_mfe_pct)
    if side < 0:
        return min_seen_low is not None and min_seen_low <= entry_price * (1.0 - break_even_after_mfe_pct)
    return False


def break_even_stop_price(
    *,
    side: int,
    entry_price: float,
    initial_stop: float | None,
    risk: RiskConfig,
) -> float:
    if not risk.breakeven_enabled or initial_stop is None:
        return entry_price
    initial_r = abs(entry_price - initial_stop)
    locked_r = max(risk.breakeven_lock_profit_r, 0.0)
    if side > 0:
        return entry_price + initial_r * locked_r
    return entry_price - initial_r * locked_r


def funding_percentile_blocks_side(
    *,
    side: int,
    percentile: float | None,
    risk: RiskConfig,
) -> tuple[bool, str]:
    if percentile is None:
        return False, ""
    if side > 0 and risk.funding_block_long_above_pct is not None and percentile > risk.funding_block_long_above_pct:
        return True, f"funding_pct_long_block({percentile:.3f})"
    if side < 0 and risk.funding_block_short_below_pct is not None and percentile < risk.funding_block_short_below_pct:
        return True, f"funding_pct_short_block({percentile:.3f})"
    if side > 0 and risk.funding_block_long_below_pct is not None and percentile < risk.funding_block_long_below_pct:
        return True, f"funding_pct_long_reverse_block({percentile:.3f})"
    if side < 0 and risk.funding_block_short_above_pct is not None and percentile > risk.funding_block_short_above_pct:
        return True, f"funding_pct_short_reverse_block({percentile:.3f})"
    return False, ""


def evaluate_entry_risk(
    *,
    atr_pct: float | None,
    latest_funding_rate: float | None,
    cooldown_bars_remaining: int,
    risk: RiskConfig,
) -> EntryRiskDecision:
    reasons: list[str] = []

    if cooldown_bars_remaining > 0:
        reasons.append("cooldown_after_loss")

    if risk.max_atr_pct is not None and atr_pct is not None and atr_pct > risk.max_atr_pct:
        reasons.append("atr_pct_above_limit")

    if (
        risk.max_abs_funding_rate is not None
        and latest_funding_rate is not None
        and abs(latest_funding_rate) > risk.max_abs_funding_rate
    ):
        reasons.append("funding_above_limit")

    scale_factor = compute_position_scale(atr_pct, risk)
    if scale_factor < risk.min_trade_scale:
        reasons.append("vol_target_below_min_scale")

    return EntryRiskDecision(
        allowed=not reasons,
        reasons=reasons,
        scale_factor=scale_factor,
    )
