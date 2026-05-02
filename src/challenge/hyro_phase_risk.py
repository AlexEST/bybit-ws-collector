from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PhaseRiskDecision:
    risk_multiplier: float
    block_new_entries: bool


def _pct_fraction(value: float | int | None, default: float) -> float:
    if value is None:
        return default
    value_f = float(value)
    if value_f >= 1.0:
        return value_f / 100.0
    return value_f


def compute_phase_risk_decision(
    *,
    phase_name: str,
    counted_profit_pct_target: float,
    daily_dd_usage_pct: float,
    config: dict[str, Any] | None,
) -> PhaseRiskDecision:
    if not config or not bool(config.get("enabled", False)):
        return PhaseRiskDecision(risk_multiplier=1.0, block_new_entries=False)

    phase_cfg = config.get(phase_name, {}) if isinstance(config.get(phase_name, {}), dict) else {}
    counted_target = _pct_fraction(counted_profit_pct_target, 0.0)
    dd_usage = _pct_fraction(daily_dd_usage_pct, 0.0)
    risk_multiplier = 1.0
    block_entries = False

    mult_50 = phase_cfg.get("reduce_risk_after_counted_profit_pct_of_target_50")
    mult_80 = phase_cfg.get("reduce_risk_after_counted_profit_pct_of_target_80")
    mult_95 = phase_cfg.get("reduce_risk_after_counted_profit_pct_of_target_95")
    if counted_target >= 0.95 and mult_95 is not None:
        risk_multiplier = min(risk_multiplier, float(mult_95))
    if counted_target >= 0.80 and mult_80 is not None:
        risk_multiplier = min(risk_multiplier, float(mult_80))
    if counted_target >= 0.50 and mult_50 is not None:
        risk_multiplier = min(risk_multiplier, float(mult_50))

    dd50 = config.get("after_daily_dd_usage_pct_50", {})
    dd70 = config.get("after_daily_dd_usage_pct_70", {})
    if dd_usage >= 0.70 and bool(dd70.get("block_new_entries", False)):
        block_entries = True
    if dd_usage >= 0.50:
        dd_mult = dd50.get("risk_multiplier")
        if dd_mult is not None:
            risk_multiplier = min(risk_multiplier, float(dd_mult))

    return PhaseRiskDecision(risk_multiplier=max(risk_multiplier, 0.0), block_new_entries=block_entries)
