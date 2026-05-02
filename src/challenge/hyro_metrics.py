from __future__ import annotations

from typing import Any

import pandas as pd

from src.challenge.hyro_rules import HyroMinTradingDayRule


def build_daily_equity(
    equity_curve: pd.DataFrame,
    *,
    initial_balance: float,
    daily_drawdown_limit_usdt: float,
    daily_drawdown_mode: str,
) -> pd.DataFrame:
    if equity_curve.empty:
        return pd.DataFrame(
            columns=[
                "date",
                "start_equity",
                "peak_equity",
                "trough_equity",
                "end_equity",
                "max_daily_dd",
                "max_daily_dd_usage_pct",
            ]
        )
    frame = equity_curve.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame["equity"] = pd.to_numeric(frame["equity"], errors="coerce")
    frame["date"] = frame["timestamp"].dt.floor("D")

    rows: list[dict[str, Any]] = []
    for date, group in frame.groupby("date", sort=True):
        group = group.sort_values("timestamp")
        start_equity = float(group["equity"].iloc[0])
        peak_equity = float(group["equity"].cummax().max())
        trough_equity = float(group["equity"].min())
        end_equity = float(group["equity"].iloc[-1])
        if daily_drawdown_mode == "swing_fixed":
            max_daily_dd = float((start_equity - group["equity"]).max())
        else:
            # standard_trailing
            running_peak = group["equity"].cummax()
            max_daily_dd = float((running_peak - group["equity"]).max())
        rows.append(
            {
                "date": date,
                "start_equity": start_equity,
                "peak_equity": peak_equity,
                "trough_equity": trough_equity,
                "end_equity": end_equity,
                "max_daily_dd": max_daily_dd,
                "max_daily_dd_usage_pct": max_daily_dd / daily_drawdown_limit_usdt if daily_drawdown_limit_usdt > 0 else 0.0,
                "daily_drawdown_limit_usdt": daily_drawdown_limit_usdt,
                "initial_balance": initial_balance,
            }
        )
    return pd.DataFrame(rows)


def compute_valid_trading_days(
    trades: pd.DataFrame,
    *,
    phase: str,
    rule: HyroMinTradingDayRule,
    initial_balance: float,
    start_time: pd.Timestamp,
    end_time: pd.Timestamp | None = None,
) -> pd.DataFrame:
    columns = [
        "date",
        "phase",
        "trade_id",
        "notional",
        "pnl",
        "pnl_pct_trade_value",
        "valid_day",
        "reason",
    ]
    if trades.empty:
        return pd.DataFrame(columns=columns)

    frame = trades.copy()
    frame["entry_time"] = pd.to_datetime(frame["entry_time"], utc=True, format="mixed")
    frame["exit_time"] = pd.to_datetime(frame["exit_time"], utc=True, format="mixed")
    frame["net_pnl"] = pd.to_numeric(frame["net_pnl"], errors="coerce")
    if "entry_notional" in frame.columns:
        frame["notional"] = pd.to_numeric(frame["entry_notional"], errors="coerce")
    else:
        frame["notional"] = pd.to_numeric(frame["entry_price"], errors="coerce") * pd.to_numeric(frame["quantity"], errors="coerce")

    frame = frame[frame["exit_time"] >= start_time].copy()
    if end_time is not None:
        frame = frame[frame["exit_time"] <= end_time]
    if frame.empty:
        return pd.DataFrame(columns=columns)

    if rule.count_by == "exit_day":
        frame["date"] = frame["exit_time"].dt.floor("D")
    else:
        frame["date"] = frame["entry_time"].dt.floor("D")

    min_notional = initial_balance * rule.min_notional_pct_initial_balance
    frame["pnl_pct_trade_value"] = frame["net_pnl"].abs() / frame["notional"].where(frame["notional"] > 0.0, pd.NA)
    frame["notional_ok"] = frame["notional"] >= min_notional
    frame["pnl_ok"] = frame["pnl_pct_trade_value"] >= rule.min_abs_trade_pnl_pct_of_trade_value
    frame["valid_day"] = frame["notional_ok"] & frame["pnl_ok"]
    frame["reason"] = "ok"
    frame.loc[~frame["notional_ok"], "reason"] = "notional_below_min"
    frame.loc[frame["notional_ok"] & ~frame["pnl_ok"], "reason"] = "pnl_below_min_pct"
    frame["phase"] = phase
    frame = frame.rename(columns={"net_pnl": "pnl"})
    return frame[columns].sort_values(["date", "trade_id"]).reset_index(drop=True)


def compute_profit_distribution(
    trades: pd.DataFrame,
    *,
    phase: str,
    target_usdt: float,
    max_daily_contribution_pct: float,
    start_time: pd.Timestamp,
    end_time: pd.Timestamp | None = None,
) -> pd.DataFrame:
    columns = [
        "date",
        "phase",
        "positive_profit",
        "max_counted_profit",
        "counted_profit",
        "excess_profit_not_counted",
    ]
    if trades.empty:
        return pd.DataFrame(columns=columns)

    frame = trades.copy()
    frame["exit_time"] = pd.to_datetime(frame["exit_time"], utc=True, format="mixed")
    frame["net_pnl"] = pd.to_numeric(frame["net_pnl"], errors="coerce")
    frame = frame[frame["exit_time"] >= start_time]
    if end_time is not None:
        frame = frame[frame["exit_time"] <= end_time]
    if frame.empty:
        return pd.DataFrame(columns=columns)

    frame["date"] = frame["exit_time"].dt.floor("D")
    grouped = frame.groupby("date", as_index=False).agg(positive_profit=("net_pnl", lambda values: values[values > 0.0].sum()))
    max_counted = target_usdt * max_daily_contribution_pct
    grouped["max_counted_profit"] = max_counted
    grouped["counted_profit"] = grouped["positive_profit"].clip(upper=max_counted)
    grouped["excess_profit_not_counted"] = grouped["positive_profit"] - grouped["counted_profit"]
    grouped["phase"] = phase
    return grouped[columns].sort_values("date").reset_index(drop=True)

