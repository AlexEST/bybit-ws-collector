from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.challenge.hyro_metrics import build_daily_equity, compute_profit_distribution, compute_valid_trading_days
from src.challenge.hyro_rules import HyroChallengeRuleSet, HyroPhaseRule


@dataclass(frozen=True)
class ChallengeWindow:
    window_id: str
    start: pd.Timestamp
    end: pd.Timestamp


def generate_challenge_windows(
    *,
    start: pd.Timestamp,
    end: pd.Timestamp,
    mode: str,
    window_months: int,
    step_months: int,
) -> list[ChallengeWindow]:
    if mode == "continuous":
        return [ChallengeWindow(window_id="window_001", start=start, end=end)]
    windows: list[ChallengeWindow] = []
    cursor = start
    index = 1
    while True:
        window_end = cursor + pd.DateOffset(months=window_months)
        if window_end > end:
            break
        windows.append(
            ChallengeWindow(
                window_id=f"window_{index:03d}",
                start=cursor,
                end=window_end,
            )
        )
        cursor = cursor + pd.DateOffset(months=step_months)
        index += 1
    return windows


def _phase_equity_curve(raw_curve: pd.DataFrame, *, start_balance: float) -> pd.DataFrame:
    frame = raw_curve.copy()
    frame["equity"] = pd.to_numeric(frame["equity"], errors="coerce")
    base_equity = float(frame["equity"].iloc[0])
    if base_equity <= 0:
        frame["equity"] = start_balance
    else:
        frame["equity"] = start_balance * (frame["equity"] / base_equity)
    return frame


def _position_risk_usdt(row: pd.Series) -> float | None:
    if "position_risk_usdt" in row and pd.notna(row["position_risk_usdt"]):
        return float(row["position_risk_usdt"])
    if "entry_stop_initial" not in row or pd.isna(row["entry_stop_initial"]):
        return None
    entry_price = pd.to_numeric(row.get("entry_price"), errors="coerce")
    stop_price = pd.to_numeric(row.get("entry_stop_initial"), errors="coerce")
    quantity = pd.to_numeric(row.get("quantity"), errors="coerce")
    if pd.isna(entry_price) or pd.isna(stop_price) or pd.isna(quantity):
        return None
    return float(abs(entry_price - stop_price) * quantity)


def _daily_dd_scan(
    equity_curve: pd.DataFrame,
    *,
    mode: str,
    daily_limit_usdt: float,
    max_loss_floor: float,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, float, float]:
    frame = equity_curve.copy().sort_values("timestamp").reset_index(drop=True)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame["equity"] = pd.to_numeric(frame["equity"], errors="coerce")

    current_day = None
    day_peak = None
    day_start = None
    max_daily_dd = 0.0
    max_loss_usage = 0.0
    dd_breach: dict[str, Any] | None = None
    max_loss_breach: dict[str, Any] | None = None

    for _, row in frame.iterrows():
        timestamp = pd.Timestamp(row["timestamp"])
        equity = float(row["equity"])
        day = timestamp.floor("D")
        if current_day != day:
            current_day = day
            day_peak = equity
            day_start = equity
        if day_peak is None or day_start is None:
            continue
        if equity > day_peak:
            day_peak = equity
        if mode == "swing_fixed":
            daily_dd = day_start - equity
        else:
            daily_dd = day_peak - equity
        max_daily_dd = max(max_daily_dd, daily_dd)
        if daily_limit_usdt > 0.0:
            max_loss_usage = max(max_loss_usage, daily_dd / daily_limit_usdt)

        if dd_breach is None and daily_dd >= daily_limit_usdt:
            dd_breach = {
                "timestamp": timestamp,
                "equity": equity,
                "daily_peak_equity": day_peak,
                "daily_dd": daily_dd,
                "rule": "daily_drawdown_breach",
            }

        if max_loss_breach is None and equity <= max_loss_floor:
            max_loss_breach = {
                "timestamp": timestamp,
                "equity": equity,
                "daily_peak_equity": day_peak,
                "daily_dd": daily_dd,
                "rule": "max_loss_breach",
            }

    return dd_breach, max_loss_breach, max_daily_dd, max_loss_usage


def _evaluate_phase(
    *,
    phase_rule: HyroPhaseRule,
    phase_name: str,
    rules: HyroChallengeRuleSet,
    phase_curve: pd.DataFrame,
    phase_trades: pd.DataFrame,
    start_balance: float,
) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    start_time = pd.Timestamp(phase_curve["timestamp"].iloc[0])
    end_time = pd.Timestamp(phase_curve["timestamp"].iloc[-1])
    daily_limit = rules.initial_balance * rules.risk.daily_drawdown_pct
    max_loss_floor = rules.initial_balance * (1.0 - rules.risk.max_loss_pct)

    daily_dd_df = build_daily_equity(
        phase_curve,
        initial_balance=rules.initial_balance,
        daily_drawdown_limit_usdt=daily_limit,
        daily_drawdown_mode=rules.risk.daily_drawdown_mode,
    )
    valid_days = compute_valid_trading_days(
        phase_trades,
        phase=phase_name,
        rule=rules.min_trading_day,
        initial_balance=rules.initial_balance,
        start_time=start_time,
        end_time=end_time,
    )
    profit_distribution = compute_profit_distribution(
        phase_trades,
        phase=phase_name,
        target_usdt=phase_rule.profit_target_usdt,
        max_daily_contribution_pct=rules.risk.profit_distribution_max_daily_contribution_pct,
        start_time=start_time,
        end_time=end_time,
    )

    if valid_days.empty:
        valid_day_counts = pd.DataFrame(columns=["date", "cum_valid_days"])
    else:
        valid_mask = valid_days["valid_day"].fillna(False).astype(bool)
        valid_day_counts = (
            valid_days.loc[valid_mask]
            .drop_duplicates(subset=["date"])
            .sort_values("date")
            .reset_index(drop=True)
        )
    valid_day_counts["cum_valid_days"] = range(1, len(valid_day_counts) + 1)
    distribution_by_day = profit_distribution.sort_values("date").copy()
    distribution_by_day["cum_counted_profit"] = distribution_by_day["counted_profit"].cumsum()
    target_day = None
    cum_valid_lookup = valid_day_counts.set_index("date")["cum_valid_days"].to_dict()
    for _, dist_row in distribution_by_day.iterrows():
        day = pd.Timestamp(dist_row["date"])
        cum_days = int(cum_valid_lookup.get(day, 0))
        if dist_row["cum_counted_profit"] >= phase_rule.profit_target_usdt and cum_days >= phase_rule.min_trading_days:
            target_day = day
            break

    dd_breach, max_loss_breach, max_daily_dd, max_daily_dd_usage = _daily_dd_scan(
        phase_curve,
        mode=rules.risk.daily_drawdown_mode,
        daily_limit_usdt=daily_limit,
        max_loss_floor=max_loss_floor,
    )

    breach_rows: list[dict[str, Any]] = []
    for breach in (dd_breach, max_loss_breach):
        if breach is None:
            continue
        breach_rows.append(
            {
                "timestamp": breach["timestamp"],
                "phase": phase_name,
                "rule": breach["rule"],
                "equity": breach["equity"],
                "daily_peak_equity": breach["daily_peak_equity"],
                "daily_dd": breach["daily_dd"],
                "max_loss_threshold": max_loss_floor,
                "position_id": pd.NA,
                "details": "",
            }
        )

    risk_limit_usdt = rules.initial_balance * rules.risk.max_risk_per_position_pct
    stop_missing = 0
    risk_breach = 0
    earliest_trade_breach_time = None
    earliest_trade_breach_reason = ""
    for _, trade in phase_trades.iterrows():
        entry_time = pd.Timestamp(pd.to_datetime(trade["entry_time"], utc=True, format="mixed"))
        stop_value = trade.get("entry_stop_initial")
        has_stop = pd.notna(stop_value)
        if rules.risk.mandatory_stop_loss and not has_stop:
            stop_missing += 1
            breach_rows.append(
                {
                    "timestamp": entry_time,
                    "phase": phase_name,
                    "rule": "mandatory_stop_loss_breach",
                    "equity": pd.NA,
                    "daily_peak_equity": pd.NA,
                    "daily_dd": pd.NA,
                    "max_loss_threshold": max_loss_floor,
                    "position_id": trade.get("trade_id"),
                    "details": "entry_stop_initial is missing",
                }
            )
            if earliest_trade_breach_time is None or entry_time < earliest_trade_breach_time:
                earliest_trade_breach_time = entry_time
                earliest_trade_breach_reason = "mandatory_stop_loss_breach"
        else:
            side = str(trade.get("side", ""))
            entry_price = pd.to_numeric(trade.get("entry_price"), errors="coerce")
            stop_price = pd.to_numeric(trade.get("entry_stop_initial"), errors="coerce")
            if side == "long" and pd.notna(entry_price) and pd.notna(stop_price) and stop_price >= entry_price:
                breach_rows.append(
                    {
                        "timestamp": entry_time,
                        "phase": phase_name,
                        "rule": "invalid_stop_setup",
                        "equity": pd.NA,
                        "daily_peak_equity": pd.NA,
                        "daily_dd": pd.NA,
                        "max_loss_threshold": max_loss_floor,
                        "position_id": trade.get("trade_id"),
                        "details": "long stop is not below entry",
                    }
                )
                if earliest_trade_breach_time is None or entry_time < earliest_trade_breach_time:
                    earliest_trade_breach_time = entry_time
                    earliest_trade_breach_reason = "invalid_stop_setup"
            if side == "short" and pd.notna(entry_price) and pd.notna(stop_price) and stop_price <= entry_price:
                breach_rows.append(
                    {
                        "timestamp": entry_time,
                        "phase": phase_name,
                        "rule": "invalid_stop_setup",
                        "equity": pd.NA,
                        "daily_peak_equity": pd.NA,
                        "daily_dd": pd.NA,
                        "max_loss_threshold": max_loss_floor,
                        "position_id": trade.get("trade_id"),
                        "details": "short stop is not above entry",
                    }
                )
                if earliest_trade_breach_time is None or entry_time < earliest_trade_breach_time:
                    earliest_trade_breach_time = entry_time
                    earliest_trade_breach_reason = "invalid_stop_setup"

        risk_usdt = _position_risk_usdt(trade)
        if risk_usdt is not None and risk_usdt > risk_limit_usdt:
            risk_breach += 1
            breach_rows.append(
                {
                    "timestamp": entry_time,
                    "phase": phase_name,
                    "rule": "max_risk_per_position_breach",
                    "equity": pd.NA,
                    "daily_peak_equity": pd.NA,
                    "daily_dd": pd.NA,
                    "max_loss_threshold": max_loss_floor,
                    "position_id": trade.get("trade_id"),
                    "details": f"risk_usdt={risk_usdt:.2f} > limit={risk_limit_usdt:.2f}",
                }
            )
            if earliest_trade_breach_time is None or entry_time < earliest_trade_breach_time:
                earliest_trade_breach_time = entry_time
                earliest_trade_breach_reason = "max_risk_per_position_breach"

    pass_timestamp = None
    if target_day is not None:
        same_day = phase_curve[phase_curve["timestamp"].dt.floor("D") == target_day]
        if same_day.empty:
            pass_timestamp = target_day + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
        else:
            pass_timestamp = pd.Timestamp(same_day["timestamp"].iloc[-1])

    earliest_breach_time = None
    earliest_breach_reason = ""
    for breach in [dd_breach, max_loss_breach]:
        if breach is None:
            continue
        ts = pd.Timestamp(breach["timestamp"])
        if earliest_breach_time is None or ts < earliest_breach_time:
            earliest_breach_time = ts
            earliest_breach_reason = str(breach["rule"])
    if earliest_trade_breach_time is not None and (earliest_breach_time is None or earliest_trade_breach_time < earliest_breach_time):
        earliest_breach_time = earliest_trade_breach_time
        earliest_breach_reason = earliest_trade_breach_reason

    passed = False
    breach_reason = ""
    if pass_timestamp is not None and (earliest_breach_time is None or pass_timestamp <= earliest_breach_time):
        passed = True
    elif earliest_breach_reason:
        breach_reason = earliest_breach_reason
    else:
        breach_reason = "target_not_reached"

    counted_profit = float(distribution_by_day["counted_profit"].sum()) if not distribution_by_day.empty else 0.0
    total_positive_profit = float(distribution_by_day["positive_profit"].sum()) if not distribution_by_day.empty else 0.0
    profit_distribution_limited = bool(
        not distribution_by_day.empty and (distribution_by_day["excess_profit_not_counted"] > 0.0).any()
    )
    if passed:
        phase_end = pass_timestamp
    elif earliest_breach_time is not None:
        phase_end = earliest_breach_time
    else:
        phase_end = end_time

    valid_days_count = int(valid_day_counts["cum_valid_days"].max()) if not valid_day_counts.empty else 0
    phase_result = {
        "phase": phase_name,
        "phase_pass": bool(passed),
        "phase_fail": bool(not passed),
        "phase_start": start_time.isoformat(),
        "phase_end": phase_end.isoformat(),
        "phase_days_elapsed": int((phase_end.floor("D") - start_time.floor("D")).days + 1),
        "phase_target_usdt": float(phase_rule.profit_target_usdt),
        "counted_profit": counted_profit,
        "counted_profit_pct_target": counted_profit / phase_rule.profit_target_usdt if phase_rule.profit_target_usdt > 0.0 else 0.0,
        "total_positive_profit": total_positive_profit,
        "valid_trading_days": valid_days_count,
        "required_trading_days": int(phase_rule.min_trading_days),
        "max_daily_dd": float(max_daily_dd),
        "max_daily_dd_usage_pct": float(max_daily_dd_usage),
        "max_loss_usage_pct": float((rules.initial_balance - float(phase_curve["equity"].min())) / (rules.initial_balance * rules.risk.max_loss_pct))
        if rules.risk.max_loss_pct > 0.0
        else 0.0,
        "risk_breach_count": int(risk_breach),
        "stop_missing_count": int(stop_missing),
        "profit_distribution_limited": profit_distribution_limited,
        "breach_reason": breach_reason,
        "final_equity": float(phase_curve["equity"].iloc[-1]),
        "min_equity": float(phase_curve["equity"].min()),
        "max_equity": float(phase_curve["equity"].max()),
    }

    breaches_df = pd.DataFrame(breach_rows).sort_values("timestamp").reset_index(drop=True) if breach_rows else pd.DataFrame(
        columns=["timestamp", "phase", "rule", "equity", "daily_peak_equity", "daily_dd", "max_loss_threshold", "position_id", "details"]
    )
    daily_dd_df["phase"] = phase_name
    valid_days["phase"] = phase_name
    profit_distribution["phase"] = phase_name
    return phase_result, breaches_df, daily_dd_df, valid_days, profit_distribution


def evaluate_challenge_window(
    *,
    equity_curve: pd.DataFrame,
    trades: pd.DataFrame,
    rules: HyroChallengeRuleSet,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if equity_curve.empty:
        raise ValueError("Equity curve is empty")
    curve = equity_curve.copy().sort_values("timestamp").reset_index(drop=True)
    curve["timestamp"] = pd.to_datetime(curve["timestamp"], utc=True, format="mixed")
    trade_frame = trades.copy()
    if not trade_frame.empty:
        trade_frame["entry_time"] = pd.to_datetime(trade_frame["entry_time"], utc=True, format="mixed")
        trade_frame["exit_time"] = pd.to_datetime(trade_frame["exit_time"], utc=True, format="mixed")

    phase_rows: list[dict[str, Any]] = []
    all_breaches: list[pd.DataFrame] = []
    all_daily_dd: list[pd.DataFrame] = []
    all_valid_days: list[pd.DataFrame] = []
    all_distribution: list[pd.DataFrame] = []

    phase_start = pd.Timestamp(curve["timestamp"].iloc[0])
    phase_start_balance = rules.initial_balance
    last_phase_end = pd.Timestamp(curve["timestamp"].iloc[-1])

    for phase in [rules.phase1, rules.phase2]:
        phase_curve_raw = curve[curve["timestamp"] >= phase_start].copy().reset_index(drop=True)
        if phase_curve_raw.empty:
            phase_rows.append(
                {
                    "phase": phase.name,
                    "phase_pass": False,
                    "phase_fail": True,
                    "phase_start": phase_start.isoformat(),
                    "phase_end": phase_start.isoformat(),
                    "phase_days_elapsed": 0,
                    "phase_target_usdt": phase.profit_target_usdt,
                    "counted_profit": 0.0,
                    "counted_profit_pct_target": 0.0,
                    "total_positive_profit": 0.0,
                    "valid_trading_days": 0,
                    "required_trading_days": phase.min_trading_days,
                    "max_daily_dd": 0.0,
                    "max_daily_dd_usage_pct": 0.0,
                    "max_loss_usage_pct": 0.0,
                    "risk_breach_count": 0,
                    "stop_missing_count": 0,
                    "profit_distribution_limited": False,
                    "breach_reason": "insufficient_data",
                    "final_equity": phase_start_balance,
                    "min_equity": phase_start_balance,
                    "max_equity": phase_start_balance,
                }
            )
            break

        phase_curve = _phase_equity_curve(phase_curve_raw, start_balance=phase_start_balance)
        if rules.phase_balance_mode == "reset_each_phase":
            phase_start_balance = rules.initial_balance
        filtered_trades = trade_frame
        if not trade_frame.empty:
            filtered_trades = trade_frame[trade_frame["entry_time"] >= phase_start].copy()

        phase_result, breaches_df, daily_dd_df, valid_df, distribution_df = _evaluate_phase(
            phase_rule=phase,
            phase_name=phase.name,
            rules=rules,
            phase_curve=phase_curve,
            phase_trades=filtered_trades,
            start_balance=phase_start_balance,
        )
        phase_rows.append(phase_result)
        all_breaches.append(breaches_df)
        all_daily_dd.append(daily_dd_df)
        all_valid_days.append(valid_df)
        all_distribution.append(distribution_df)

        last_phase_end = pd.Timestamp(phase_result["phase_end"])
        if not phase_result["phase_pass"]:
            break
        phase_start = last_phase_end
        if rules.phase_balance_mode == "cumulative":
            phase_start_balance = float(phase_result["final_equity"])

    phase_results = pd.DataFrame(phase_rows)
    breaches = pd.concat(all_breaches, ignore_index=True) if all_breaches else pd.DataFrame()
    daily_dd = pd.concat(all_daily_dd, ignore_index=True) if all_daily_dd else pd.DataFrame()
    valid_days = pd.concat(all_valid_days, ignore_index=True) if all_valid_days else pd.DataFrame()
    distribution = pd.concat(all_distribution, ignore_index=True) if all_distribution else pd.DataFrame()
    return phase_results, breaches, daily_dd, valid_days, distribution
