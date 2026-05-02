from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import pandas as pd


EPSILON = 1e-12


@dataclass(frozen=True)
class PhaseRule:
    name: str
    profit_target_pct: float
    min_trading_days: int
    daily_drawdown_pct: float
    max_loss_pct: float


@dataclass(frozen=True)
class HyroChallengeRules:
    name: str
    initial_balance: float
    currency: str
    platform: str
    model: str
    trailing_daily_drawdown: bool = True
    max_risk_per_trade_pct: float = 0.03
    stop_loss_required: bool = True
    include_fees_in_risk: bool = True
    profit_distribution_max_share: float = 0.40
    min_trade_notional_pct_for_day: float = 0.05
    min_trade_pnl_pct_for_day: float = 0.01
    phases: tuple[PhaseRule, ...] = ()

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "HyroChallengeRules":
        challenge = payload.get("challenge", payload)
        phases_payload = challenge.get("phases", [])
        phases: list[PhaseRule] = []
        for index, phase_payload in enumerate(phases_payload, start=1):
            phase_name = phase_payload.get("name", f"phase_{index}")
            phases.append(
                PhaseRule(
                    name=phase_name,
                    profit_target_pct=float(phase_payload.get("profit_target_pct", phase_payload.get("profit_target", 0.0))),
                    min_trading_days=int(phase_payload.get("min_trading_days", 0)),
                    daily_drawdown_pct=float(phase_payload.get("daily_drawdown_pct", challenge.get("daily_drawdown_pct", 0.05))),
                    max_loss_pct=float(phase_payload.get("max_loss_pct", challenge.get("max_loss_pct", 0.10))),
                )
            )
        return cls(
            name=str(challenge.get("name", "hyrotrader_two_step")),
            initial_balance=float(challenge.get("initial_balance", 5000.0)),
            currency=str(challenge.get("currency", "USDT")),
            platform=str(challenge.get("platform", "bybit")),
            model=str(challenge.get("model", "two_step")),
            trailing_daily_drawdown=bool(challenge.get("trailing_daily_drawdown", True)),
            max_risk_per_trade_pct=float(challenge.get("max_risk_per_trade_pct", 0.03)),
            stop_loss_required=bool(challenge.get("stop_loss_required", True)),
            include_fees_in_risk=bool(challenge.get("include_fees_in_risk", True)),
            profit_distribution_max_share=float(challenge.get("profit_distribution_max_share", 0.40)),
            min_trade_notional_pct_for_day=float(challenge.get("min_trade_notional_pct_for_day", 0.05)),
            min_trade_pnl_pct_for_day=float(challenge.get("min_trade_pnl_pct_for_day", 0.01)),
            phases=tuple(phases),
        )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["phases"] = [asdict(phase) for phase in self.phases]
        return payload


def _prepare_trade_risk_table(trades: pd.DataFrame, rules: HyroChallengeRules) -> pd.DataFrame:
    if trades.empty:
        return pd.DataFrame(
            columns=[
                "trade_id",
                "entry_time",
                "exit_time",
                "side",
                "entry_price",
                "quantity",
                "entry_notional",
                "entry_stop_initial",
                "risk_amount",
                "risk_pct",
                "has_stop",
                "risk_breached",
                "qualifies_trading_day",
                "exit_day",
                "positive_pnl",
                "net_pnl",
            ]
        )

    frame = trades.copy()
    frame["entry_time"] = pd.to_datetime(frame["entry_time"], utc=True, format="mixed")
    frame["exit_time"] = pd.to_datetime(frame["exit_time"], utc=True, format="mixed")
    frame["entry_price"] = pd.to_numeric(frame["entry_price"], errors="coerce")
    frame["quantity"] = pd.to_numeric(frame["quantity"], errors="coerce")
    frame["net_pnl"] = pd.to_numeric(frame["net_pnl"], errors="coerce")
    frame["fees"] = pd.to_numeric(frame.get("fees", pd.Series([0.0] * len(frame))), errors="coerce").fillna(0.0)

    if "entry_notional" in frame.columns:
        frame["entry_notional"] = pd.to_numeric(frame["entry_notional"], errors="coerce")
    else:
        frame["entry_notional"] = frame["entry_price"] * frame["quantity"]
    frame["entry_notional"] = frame["entry_notional"].fillna(frame["entry_price"] * frame["quantity"])

    if "entry_stop_initial" in frame.columns:
        frame["entry_stop_initial"] = pd.to_numeric(frame["entry_stop_initial"], errors="coerce")
    else:
        frame["entry_stop_initial"] = pd.NA

    frame["has_stop"] = frame["entry_stop_initial"].notna()
    raw_risk = (frame["entry_price"] - frame["entry_stop_initial"]).abs() * frame["quantity"]
    frame["risk_amount"] = raw_risk.fillna(0.0)
    if rules.include_fees_in_risk:
        frame["risk_amount"] = frame["risk_amount"] + frame["fees"]
    frame["risk_pct"] = frame["risk_amount"] / rules.initial_balance
    frame["risk_breached"] = frame["risk_pct"] > (rules.max_risk_per_trade_pct + EPSILON)

    min_notional = rules.min_trade_notional_pct_for_day * rules.initial_balance
    pnl_ratio = frame["net_pnl"].abs() / frame["entry_notional"].where(frame["entry_notional"] > 0.0, pd.NA)
    frame["qualifies_trading_day"] = (frame["entry_notional"] >= min_notional) & (
        pnl_ratio >= (rules.min_trade_pnl_pct_for_day - EPSILON)
    )
    frame["exit_day"] = frame["exit_time"].dt.floor("D")
    frame["positive_pnl"] = frame["net_pnl"].where(frame["net_pnl"] > 0.0, 0.0)

    ordered_columns = [
        "trade_id",
        "entry_time",
        "exit_time",
        "side",
        "entry_price",
        "quantity",
        "entry_notional",
        "entry_stop_initial",
        "risk_amount",
        "risk_pct",
        "has_stop",
        "risk_breached",
        "qualifies_trading_day",
        "exit_day",
        "positive_pnl",
        "net_pnl",
    ]
    for column in ordered_columns:
        if column not in frame.columns:
            frame[column] = pd.NA
    return frame[ordered_columns].sort_values("exit_time").reset_index(drop=True)


def _phase_result_template(phase_name: str, start_time: pd.Timestamp, start_index: int, initial_balance: float) -> dict[str, Any]:
    return {
        "phase": phase_name,
        "passed": False,
        "failed": False,
        "status": "running",
        "fail_reason": "",
        "start_time": start_time.isoformat(),
        "end_time": None,
        "start_index": int(start_index),
        "end_index": None,
        "initial_balance": float(initial_balance),
        "final_balance": float(initial_balance),
        "target_balance": None,
        "min_balance": float(initial_balance),
        "max_balance": float(initial_balance),
        "max_daily_drawdown_abs": 0.0,
        "max_daily_drawdown_pct": 0.0,
        "qualified_trading_days": 0,
        "required_trading_days": 0,
        "profit_distribution_share": 0.0,
        "max_risk_pct_seen": 0.0,
        "risk_breach_count": 0,
        "stop_missing_count": 0,
    }


def _evaluate_phase(
    *,
    equity_curve: pd.DataFrame,
    trade_risk: pd.DataFrame,
    phase_rule: PhaseRule,
    rules: HyroChallengeRules,
    start_index: int,
) -> dict[str, Any]:
    if start_index >= len(equity_curve):
        start_time = pd.Timestamp(equity_curve["timestamp"].iloc[-1])
        result = _phase_result_template(phase_rule.name, start_time, start_index, rules.initial_balance)
        result["status"] = "insufficient_data"
        result["failed"] = True
        result["fail_reason"] = "no_bars_left_for_phase"
        result["required_trading_days"] = int(phase_rule.min_trading_days)
        result["target_balance"] = rules.initial_balance * (1.0 + phase_rule.profit_target_pct)
        return result

    timestamps = pd.to_datetime(equity_curve["timestamp"], utc=True, format="mixed")
    source_equity = pd.to_numeric(equity_curve["equity"], errors="coerce")
    source_returns = source_equity.pct_change().fillna(0.0)
    start_time = pd.Timestamp(timestamps.iloc[start_index])

    result = _phase_result_template(phase_rule.name, start_time, start_index, rules.initial_balance)
    result["required_trading_days"] = int(phase_rule.min_trading_days)
    result["target_balance"] = rules.initial_balance * (1.0 + phase_rule.profit_target_pct)

    phase_equity = rules.initial_balance
    min_balance = phase_equity
    max_balance = phase_equity
    max_daily_drawdown_abs = 0.0
    max_daily_drawdown_pct = 0.0
    peak_for_day = phase_equity
    start_for_day = phase_equity
    current_day = start_time.floor("D")

    phase_trades = trade_risk[trade_risk["exit_time"] >= start_time].copy().sort_values("exit_time").reset_index(drop=True)
    trade_pointer = 0
    qualified_days: set[pd.Timestamp] = set()
    positive_by_day: dict[pd.Timestamp, float] = {}
    max_risk_pct_seen = 0.0
    risk_breach_count = 0
    stop_missing_count = 0

    max_loss_floor = rules.initial_balance * (1.0 - phase_rule.max_loss_pct)
    pass_index: int | None = None
    fail_index: int | None = None
    fail_reason = ""

    for index in range(start_index, len(equity_curve)):
        timestamp = pd.Timestamp(timestamps.iloc[index])
        if index > start_index:
            phase_equity *= 1.0 + float(source_returns.iloc[index])

        day = timestamp.floor("D")
        if day != current_day:
            current_day = day
            peak_for_day = phase_equity
            start_for_day = phase_equity

        if phase_equity > peak_for_day:
            peak_for_day = phase_equity

        if rules.trailing_daily_drawdown:
            daily_floor = peak_for_day * (1.0 - phase_rule.daily_drawdown_pct)
            daily_drawdown_abs = peak_for_day - phase_equity
        else:
            daily_floor = start_for_day - rules.initial_balance * phase_rule.daily_drawdown_pct
            daily_drawdown_abs = start_for_day - phase_equity
        daily_drawdown_pct = daily_drawdown_abs / peak_for_day if peak_for_day > 0.0 else 0.0

        max_daily_drawdown_abs = max(max_daily_drawdown_abs, daily_drawdown_abs)
        max_daily_drawdown_pct = max(max_daily_drawdown_pct, daily_drawdown_pct)
        min_balance = min(min_balance, phase_equity)
        max_balance = max(max_balance, phase_equity)

        while trade_pointer < len(phase_trades) and pd.Timestamp(phase_trades.iloc[trade_pointer]["exit_time"]) <= timestamp:
            trade_row = phase_trades.iloc[trade_pointer]
            if bool(trade_row["qualifies_trading_day"]):
                qualified_days.add(pd.Timestamp(trade_row["exit_day"]))
            exit_day = pd.Timestamp(trade_row["exit_day"])
            positive_by_day[exit_day] = positive_by_day.get(exit_day, 0.0) + float(trade_row["positive_pnl"])

            has_stop = bool(trade_row["has_stop"])
            risk_breached = bool(trade_row["risk_breached"])
            risk_pct = float(trade_row["risk_pct"]) if pd.notna(trade_row["risk_pct"]) else 0.0
            max_risk_pct_seen = max(max_risk_pct_seen, risk_pct)
            if rules.stop_loss_required and not has_stop:
                stop_missing_count += 1
                if fail_index is None:
                    fail_index = index
                    fail_reason = "stop_loss_missing"
            if risk_breached:
                risk_breach_count += 1
                if fail_index is None:
                    fail_index = index
                    fail_reason = "max_risk_per_trade_breach"
            trade_pointer += 1

        if phase_equity <= (max_loss_floor + EPSILON):
            if fail_index is None:
                fail_index = index
                fail_reason = "max_loss_breach"

        if phase_equity <= (daily_floor + EPSILON):
            if fail_index is None:
                fail_index = index
                fail_reason = "daily_drawdown_breach"

        total_positive = sum(positive_by_day.values())
        max_day_positive = max(positive_by_day.values()) if positive_by_day else 0.0
        profit_distribution_share = (max_day_positive / total_positive) if total_positive > 0.0 else 0.0
        qualified_day_count = len(qualified_days)

        target_hit = phase_equity >= (result["target_balance"] - EPSILON)
        min_days_hit = qualified_day_count >= phase_rule.min_trading_days
        distribution_ok = (
            total_positive <= 0.0
            or profit_distribution_share <= (rules.profit_distribution_max_share + EPSILON)
        )
        if target_hit and min_days_hit and distribution_ok and fail_index is None:
            pass_index = index
            result["status"] = "passed"
            result["passed"] = True
            break

        if fail_index is not None:
            result["status"] = "failed"
            result["failed"] = True
            break

    if pass_index is None and fail_index is None:
        fail_index = len(equity_curve) - 1
        fail_reason = "target_not_reached"
        result["status"] = "failed"
        result["failed"] = True

    end_index = pass_index if pass_index is not None else fail_index
    end_time = pd.Timestamp(timestamps.iloc[end_index]) if end_index is not None else pd.Timestamp(timestamps.iloc[-1])
    final_balance = phase_equity if end_index is not None else rules.initial_balance

    total_positive = sum(positive_by_day.values())
    max_day_positive = max(positive_by_day.values()) if positive_by_day else 0.0
    profit_distribution_share = (max_day_positive / total_positive) if total_positive > 0.0 else 0.0

    result["end_time"] = end_time.isoformat()
    result["end_index"] = int(end_index) if end_index is not None else None
    result["final_balance"] = float(final_balance)
    result["min_balance"] = float(min_balance)
    result["max_balance"] = float(max_balance)
    result["max_daily_drawdown_abs"] = float(max_daily_drawdown_abs)
    result["max_daily_drawdown_pct"] = float(max_daily_drawdown_pct)
    result["qualified_trading_days"] = int(len(qualified_days))
    result["profit_distribution_share"] = float(profit_distribution_share)
    result["max_risk_pct_seen"] = float(max_risk_pct_seen)
    result["risk_breach_count"] = int(risk_breach_count)
    result["stop_missing_count"] = int(stop_missing_count)
    if result["failed"] and not result["fail_reason"]:
        result["fail_reason"] = fail_reason

    return result


def evaluate_hyro_two_step(
    *,
    equity_curve: pd.DataFrame,
    trades: pd.DataFrame,
    rules: HyroChallengeRules,
) -> tuple[pd.DataFrame, dict[str, Any], pd.DataFrame]:
    if equity_curve.empty:
        raise ValueError("Equity curve is empty")
    if len(rules.phases) == 0:
        raise ValueError("Challenge rules must define at least one phase")

    curve = equity_curve.copy()
    curve["timestamp"] = pd.to_datetime(curve["timestamp"], utc=True, format="mixed")
    curve = curve.sort_values("timestamp").reset_index(drop=True)

    trade_risk = _prepare_trade_risk_table(trades, rules)
    phase_rows: list[dict[str, Any]] = []
    start_index = 0

    for phase_rule in rules.phases:
        phase_result = _evaluate_phase(
            equity_curve=curve,
            trade_risk=trade_risk,
            phase_rule=phase_rule,
            rules=rules,
            start_index=start_index,
        )
        phase_rows.append(phase_result)
        if not phase_result["passed"]:
            break
        next_index = int(phase_result["end_index"]) + 1
        start_index = next_index
        if start_index >= len(curve):
            break

    phases_df = pd.DataFrame(phase_rows)
    challenge_passed = len(phase_rows) == len(rules.phases) and bool(phases_df["passed"].all())
    summary = {
        "challenge_name": rules.name,
        "model": rules.model,
        "platform": rules.platform,
        "currency": rules.currency,
        "initial_balance": rules.initial_balance,
        "phases_total": len(rules.phases),
        "phases_completed": int(phases_df["passed"].sum()) if not phases_df.empty else 0,
        "challenge_passed": bool(challenge_passed),
        "failed_phase": None,
        "fail_reason": "",
    }
    if not challenge_passed and not phases_df.empty:
        failed_rows = phases_df[phases_df["passed"] == False]  # noqa: E712
        if not failed_rows.empty:
            failed = failed_rows.iloc[0]
            summary["failed_phase"] = failed["phase"]
            summary["fail_reason"] = failed.get("fail_reason", "")

    return phases_df, summary, trade_risk
