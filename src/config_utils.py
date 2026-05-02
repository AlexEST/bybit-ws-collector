from __future__ import annotations

import copy
from typing import Any


def normalize_config_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize user-facing config aliases into the internal backtest schema."""
    normalized = copy.deepcopy(payload)
    execution = normalized.setdefault("execution", {})
    risk = normalized.setdefault("risk", {})
    data = normalized.setdefault("data", {})
    portfolio = normalized.get("portfolio", {})
    strategy = normalized.get("strategy", {})
    hyro_guardrails = normalized.get("hyro_guardrails", {})

    taker_fee_bps = execution.pop("taker_fee_bps", None)
    if taker_fee_bps is not None:
        execution["fee_rate"] = float(taker_fee_bps) / 10_000.0
    maker_fee_bps = execution.get("maker_fee_bps")
    order_type = execution.get("order_type")
    if "fee_rate" not in execution and maker_fee_bps is not None and taker_fee_bps is not None:
        if order_type == "maker":
            execution["fee_rate"] = float(maker_fee_bps) / 10_000.0
        else:
            execution["fee_rate"] = float(taker_fee_bps) / 10_000.0

    if isinstance(portfolio, dict):
        initial_equity = portfolio.get("initial_equity")
        if initial_equity is not None and "initial_cash" not in execution:
            execution["initial_cash"] = float(initial_equity)
        risk_per_trade_pct = portfolio.get("risk_per_trade_pct")
        if risk_per_trade_pct is not None:
            execution["risk_per_trade_fraction"] = float(risk_per_trade_pct) / 100.0
        max_leverage = portfolio.get("max_leverage")
        if max_leverage is not None:
            execution["max_leverage"] = float(max_leverage)
            if "leverage" not in execution:
                execution["leverage"] = float(max_leverage)

    if isinstance(hyro_guardrails, dict):
        if "stop_must_exist_at_entry" in hyro_guardrails:
            execution["stop_must_exist_at_entry"] = bool(hyro_guardrails["stop_must_exist_at_entry"])
        if "reject_trade_if_stop_risk_exceeds_usdt" in hyro_guardrails:
            execution["reject_trade_if_stop_risk_exceeds_usdt"] = float(hyro_guardrails["reject_trade_if_stop_risk_exceeds_usdt"])
        if "max_firm_risk_per_position_pct" in hyro_guardrails and "max_firm_risk_per_position_fraction" not in execution:
            execution["max_firm_risk_per_position_fraction"] = float(hyro_guardrails["max_firm_risk_per_position_pct"]) / 100.0
        if "max_internal_risk_per_trade_pct" in hyro_guardrails and "max_internal_risk_per_trade_fraction" not in execution:
            execution["max_internal_risk_per_trade_fraction"] = float(hyro_guardrails["max_internal_risk_per_trade_pct"]) / 100.0

    data_start = data.pop("start", None)
    data_end = data.pop("end", None)
    if data_start is not None:
        normalized["start"] = data_start
    if data_end is not None:
        normalized["end"] = data_end

    if isinstance(strategy, dict):
        if "donchian_n" in strategy:
            strategy["donchian_window"] = strategy.pop("donchian_n")
        if "atr_mult" in strategy:
            strategy["atr_multiplier"] = strategy.pop("atr_mult")

    risk_overlays = normalized.get("risk_overlays", {})
    if isinstance(risk_overlays, dict):
        breakeven = risk_overlays.get("breakeven", {})
        if isinstance(breakeven, dict):
            risk["break_even_after_mfe_pct"] = None
            if "enabled" in breakeven:
                risk["breakeven_enabled"] = breakeven["enabled"]
            if "apply_to_long" in breakeven:
                risk["breakeven_apply_to_long"] = breakeven["apply_to_long"]
            if "apply_to_short" in breakeven:
                risk["breakeven_apply_to_short"] = breakeven["apply_to_short"]
            if "trigger_mfe_r" in breakeven:
                risk["breakeven_trigger_mfe_r"] = breakeven["trigger_mfe_r"]
            if "lock_profit_r" in breakeven:
                risk["breakeven_lock_profit_r"] = breakeven["lock_profit_r"]
            if "min_bars_before_activation" in breakeven:
                risk["breakeven_min_bars_before_activation"] = breakeven["min_bars_before_activation"]

    return normalized
