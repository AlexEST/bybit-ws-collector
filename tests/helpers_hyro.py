from __future__ import annotations

import pandas as pd

from src.challenge.hyro_rules import HyroChallengeRuleSet


def make_rules(**overrides):
    payload = {
        "challenge": {
            "name": "hyrotrader_5k_two_step",
            "initial_balance": 5000.0,
            "currency": "USDT",
            "platform": "bybit",
            "model": "two_step",
            "phase1_min_trading_days": 10,
            "phase2_min_trading_days": 5,
            "strict_10_days_each_phase": False,
            "phase_balance_mode": "reset_each_phase",
        },
        "phase1": {
            "profit_target_pct": 10.0,
            "profit_target_usdt": 500.0,
            "min_trading_days": 10,
        },
        "phase2": {
            "profit_target_pct": 5.0,
            "profit_target_usdt": 250.0,
            "min_trading_days": 5,
        },
        "rules": {
            "daily_drawdown_pct": 5.0,
            "max_loss_pct": 10.0,
            "max_risk_per_position_pct": 3.0,
            "mandatory_stop_loss": True,
            "stop_loss_grace_minutes": 5,
            "profit_distribution_max_daily_contribution_pct": 40.0,
            "include_unrealized_pnl_in_dd": True,
            "daily_reset_timezone": "UTC",
            "daily_drawdown_mode": "standard_trailing",
        },
        "min_trading_day": {
            "min_notional_pct_initial_balance": 5.0,
            "min_abs_trade_pnl_pct_of_trade_value": 1.0,
            "count_by": "exit_day",
        },
        "challenge_simulation": {
            "mode": "rolling_windows",
            "window_months": 6,
            "step_months": 1,
        },
    }
    for key, value in overrides.items():
        if key == "rules":
            payload["rules"].update(value)
        elif key == "challenge":
            payload["challenge"].update(value)
        elif key == "phase1":
            payload["phase1"].update(value)
        elif key == "phase2":
            payload["phase2"].update(value)
        elif key == "min_trading_day":
            payload["min_trading_day"].update(value)
        elif key == "challenge_simulation":
            payload["challenge_simulation"].update(value)
        else:
            payload[key] = value
    return HyroChallengeRuleSet.from_payload(payload)


def make_equity_curve(values: list[float], start: str = "2024-01-01 00:00:00+00:00", freq: str = "4H") -> pd.DataFrame:
    normalized_freq = freq.replace("H", "h")
    timestamps = pd.date_range(start=start, periods=len(values), freq=normalized_freq, tz="UTC")
    return pd.DataFrame({"timestamp": timestamps, "equity": values, "cash": values, "exposure_notional": 0.0})


def make_trades(rows: list[dict]) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=["trade_id", "entry_time", "exit_time", "side", "entry_price", "entry_stop_initial", "quantity", "net_pnl", "entry_notional"])
    frame = pd.DataFrame(rows)
    frame["entry_time"] = pd.to_datetime(frame["entry_time"], utc=True)
    frame["exit_time"] = pd.to_datetime(frame["exit_time"], utc=True)
    return frame
