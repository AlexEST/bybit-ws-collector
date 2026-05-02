from __future__ import annotations

from dataclasses import dataclass
from datetime import time
from typing import Any

import pandas as pd

from src.research_intraday.prop_rules import PropRuleState


def _parse_hhmm(value: str | float | None) -> time | None:
    if value is None or pd.isna(value):
        return None
    text = str(value)
    if ":" not in text:
        return None
    hour, minute = text.split(":")
    return time(hour=int(hour), minute=int(minute))


def _entry_fill(raw_open: float, side: int, slippage_bps: float) -> float:
    slip = slippage_bps / 10_000.0
    if side > 0:
        return raw_open * (1.0 + slip)
    return raw_open * (1.0 - slip)


def _market_exit_fill(raw_price: float, side: int, slippage_bps: float) -> float:
    slip = slippage_bps / 10_000.0
    if side > 0:
        return raw_price * (1.0 - slip)
    return raw_price * (1.0 + slip)


def _stop_exit_fill(side: int, stop_price: float, bar_open: float, slippage_bps: float, stop_extra_slippage_bps: float) -> float:
    total_bps = slippage_bps + stop_extra_slippage_bps
    if side > 0:
        raw = min(stop_price, bar_open)
        return _market_exit_fill(raw, side, total_bps)
    raw = max(stop_price, bar_open)
    return _market_exit_fill(raw, side, total_bps)


def _tp_exit_fill(side: int, tp_price: float, slippage_bps: float) -> float:
    return _market_exit_fill(tp_price, side, slippage_bps)


def _fee(notional: float, taker_fee_pct: float) -> float:
    return abs(notional) * (taker_fee_pct / 100.0)


@dataclass
class OpenPosition:
    trade_id: int
    strategy_name: str
    symbol: str
    side: int
    entry_time: pd.Timestamp
    entry_idx: int
    entry_price: float
    stop_price: float
    take_profit_price: float | None
    qty: float
    risk_amount: float
    planned_rr: float | None
    session_tag: str
    daily_dd_at_entry: float
    total_dd_at_entry: float
    time_exit_utc: time | None
    tp_mode: str
    entry_fee: float
    entry_slippage_cost: float
    meta: dict[str, Any]


def run_intraday_backtest(
    *,
    bars: pd.DataFrame,
    signals: pd.DataFrame,
    config: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    if bars.empty:
        raise ValueError("Bars are empty")

    portfolio_cfg = config.get("portfolio", {})
    execution_cfg = config.get("execution", {})
    risk_cfg = config.get("risk", config.get("prop_rules", {}))
    prop_cfg = config.get("prop_rules", {})
    data_cfg = config.get("data", {})

    initial_equity = float(portfolio_cfg.get("initial_equity", 5000.0))
    risk_per_trade_pct = float(risk_cfg.get("risk_per_trade_pct", portfolio_cfg.get("risk_per_trade_pct", 0.5)))
    max_risk_per_trade_pct = float(risk_cfg.get("max_risk_per_trade_pct", 1.0))
    risk_per_trade_pct = min(risk_per_trade_pct, max_risk_per_trade_pct)
    max_leverage = float(portfolio_cfg.get("max_leverage", 2.0))

    taker_fee_pct = float(execution_cfg.get("taker_fee_pct", 0.055))
    slippage_bps = float(execution_cfg.get("slippage_bps", 5.0))
    stop_extra_slippage_bps = float(execution_cfg.get("stop_extra_slippage_bps", 5.0))
    conservative_sl_tp = bool(execution_cfg.get("conservative_same_bar_sl_tp", True))

    max_simultaneous = int(risk_cfg.get("max_simultaneous_trades", prop_cfg.get("max_simultaneous_open_trades", 2)))
    daily_dd_stop_pct = float(prop_cfg.get("daily_drawdown_stop_pct", risk_cfg.get("daily_drawdown_stop_pct", 4.0)))
    total_dd_stop_pct = float(prop_cfg.get("total_drawdown_stop_pct", risk_cfg.get("total_drawdown_stop_pct", 8.0)))
    force_flat_on_daily = bool(prop_cfg.get("force_flat_on_daily_dd_stop", True))
    stop_after_daily = bool(prop_cfg.get("stop_trading_after_daily_dd_stop", True))
    stop_after_total = bool(prop_cfg.get("stop_trading_after_total_dd_stop", True))

    bars_frame = bars.copy().sort_values("timestamp").reset_index(drop=True)
    bars_frame["timestamp"] = pd.to_datetime(bars_frame["timestamp"], utc=True, format="mixed")
    for column in ("open", "high", "low", "close", "volume"):
        bars_frame[column] = pd.to_numeric(bars_frame[column], errors="coerce")
    if "vwap" not in bars_frame.columns:
        bars_frame["vwap"] = pd.NA

    signals_frame = signals.copy()
    if signals_frame.empty:
        signals_frame = pd.DataFrame(columns=["signal_time", "side", "stop_price", "take_profit_price", "rr", "strategy_name", "session_tag", "time_exit_utc", "tp_mode", "meta"])
    signals_frame["signal_time"] = pd.to_datetime(signals_frame["signal_time"], utc=True, format="mixed")
    signals_frame = signals_frame.sort_values("signal_time").reset_index(drop=True)

    signal_index_lookup = {ts: idx for idx, ts in enumerate(bars_frame["timestamp"])}
    scheduled_entries: dict[int, list[dict[str, Any]]] = {}
    for _, signal in signals_frame.iterrows():
        signal_idx = signal_index_lookup.get(pd.Timestamp(signal["signal_time"]))
        if signal_idx is None:
            continue
        entry_idx = signal_idx + 1
        if entry_idx >= len(bars_frame):
            continue
        scheduled_entries.setdefault(entry_idx, []).append(signal.to_dict())

    prop_state = PropRuleState(
        initial_equity=initial_equity,
        daily_drawdown_stop_pct=daily_dd_stop_pct,
        total_drawdown_stop_pct=total_dd_stop_pct,
        daily_reset_timezone=str(prop_cfg.get("daily_reset_timezone", "UTC")),
        include_unrealized_pnl=bool(prop_cfg.get("include_unrealized_pnl", True)),
    )

    open_positions: list[OpenPosition] = []
    trades: list[dict[str, Any]] = []
    equity_rows: list[dict[str, Any]] = []
    daily_rows: list[dict[str, Any]] = []
    rule_events: list[dict[str, Any]] = []

    cash = initial_equity
    realized_pnl = 0.0
    fees_paid = 0.0
    trade_id = 1

    def _mtm_equity(mark_price: float) -> tuple[float, float]:
        unrealized = 0.0
        for position in open_positions:
            unrealized += (mark_price - position.entry_price) * position.qty * (1.0 if position.side > 0 else -1.0)
        return cash + unrealized, unrealized

    for idx, row in bars_frame.iterrows():
        timestamp = pd.Timestamp(row["timestamp"])
        bar_open = float(row["open"])
        bar_high = float(row["high"])
        bar_low = float(row["low"])
        bar_close = float(row["close"])
        mark_equity_before, unrealized_before = _mtm_equity(bar_close)
        state = prop_state.update(timestamp, mark_equity_before)

        # Force-flat on risk-stop events.
        if (state["daily_stop_now"] and force_flat_on_daily) or (state["total_stop_now"] and stop_after_total):
            for position in list(open_positions):
                exit_fill = _market_exit_fill(bar_close, position.side, slippage_bps)
                exit_notional = exit_fill * position.qty
                exit_fee = _fee(exit_notional, taker_fee_pct)
                gross_pnl = (exit_fill - position.entry_price) * position.qty * (1.0 if position.side > 0 else -1.0)
                net_pnl = gross_pnl - (position.entry_fee + exit_fee)
                cash += gross_pnl - exit_fee
                realized_pnl += net_pnl
                fees_paid += exit_fee
                trades.append(
                    {
                        "trade_id": position.trade_id,
                        "strategy_name": position.strategy_name,
                        "symbol": position.symbol,
                        "side": "long" if position.side > 0 else "short",
                        "entry_time": position.entry_time,
                        "entry_price": position.entry_price,
                        "stop_price": position.stop_price,
                        "take_profit_price": position.take_profit_price,
                        "exit_time": timestamp,
                        "exit_price": exit_fill,
                        "qty": position.qty,
                        "notional": position.entry_price * position.qty,
                        "risk_amount": position.risk_amount,
                        "planned_rr": position.planned_rr,
                        "realized_rr": net_pnl / position.risk_amount if position.risk_amount > 0 else pd.NA,
                        "gross_pnl": gross_pnl,
                        "fees": position.entry_fee + exit_fee,
                        "slippage_cost_estimate": position.entry_slippage_cost + abs(exit_fill - bar_close) * position.qty,
                        "net_pnl": net_pnl,
                        "return_pct_equity": (net_pnl / max(position.risk_amount / (risk_per_trade_pct / 100.0), 1e-9)) * 100.0 if risk_per_trade_pct > 0 else pd.NA,
                        "exit_reason": "daily_dd_stop" if state["daily_stop_now"] else "total_dd_stop",
                        "bars_held": idx - position.entry_idx,
                        "session_tag": position.session_tag,
                        "daily_dd_at_entry": position.daily_dd_at_entry,
                        "total_dd_at_entry": position.total_dd_at_entry,
                    }
                )
                open_positions.remove(position)
                rule_events.append(
                    {
                        "timestamp": timestamp,
                        "rule": "daily_dd_stop" if state["daily_stop_now"] else "total_dd_stop",
                        "details": f"Forced flat trade_id={position.trade_id}",
                    }
                )

        # Exit checks (SL/TP/time exit)
        for position in list(open_positions):
            exit_reason = None
            exit_fill = None
            tp_price = position.take_profit_price
            if position.tp_mode == "dynamic_current_vwap" and pd.notna(row.get("vwap")):
                tp_price = float(row["vwap"])

            if position.time_exit_utc is not None and timestamp.time() >= position.time_exit_utc:
                exit_reason = "time_exit"
                exit_fill = _market_exit_fill(bar_open, position.side, slippage_bps)
            else:
                if position.side > 0:
                    sl_hit = bar_low <= position.stop_price
                    tp_hit = tp_price is not None and bar_high >= tp_price
                    if sl_hit and tp_hit and conservative_sl_tp:
                        exit_reason = "stop_loss"
                        exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                    elif sl_hit:
                        exit_reason = "stop_loss"
                        exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                    elif tp_hit:
                        exit_reason = "take_profit"
                        exit_fill = _tp_exit_fill(position.side, float(tp_price), slippage_bps)
                else:
                    sl_hit = bar_high >= position.stop_price
                    tp_hit = tp_price is not None and bar_low <= tp_price
                    if sl_hit and tp_hit and conservative_sl_tp:
                        exit_reason = "stop_loss"
                        exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                    elif sl_hit:
                        exit_reason = "stop_loss"
                        exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                    elif tp_hit:
                        exit_reason = "take_profit"
                        exit_fill = _tp_exit_fill(position.side, float(tp_price), slippage_bps)

            if exit_reason is None or exit_fill is None:
                continue
            exit_notional = exit_fill * position.qty
            exit_fee = _fee(exit_notional, taker_fee_pct)
            gross_pnl = (exit_fill - position.entry_price) * position.qty * (1.0 if position.side > 0 else -1.0)
            net_pnl = gross_pnl - (position.entry_fee + exit_fee)
            cash += gross_pnl - exit_fee
            realized_pnl += net_pnl
            fees_paid += exit_fee
            trades.append(
                {
                    "trade_id": position.trade_id,
                    "strategy_name": position.strategy_name,
                    "symbol": position.symbol,
                    "side": "long" if position.side > 0 else "short",
                    "entry_time": position.entry_time,
                    "entry_price": position.entry_price,
                    "stop_price": position.stop_price,
                    "take_profit_price": position.take_profit_price,
                    "exit_time": timestamp,
                    "exit_price": exit_fill,
                    "qty": position.qty,
                    "notional": position.entry_price * position.qty,
                    "risk_amount": position.risk_amount,
                    "planned_rr": position.planned_rr,
                    "realized_rr": net_pnl / position.risk_amount if position.risk_amount > 0 else pd.NA,
                    "gross_pnl": gross_pnl,
                    "fees": position.entry_fee + exit_fee,
                    "slippage_cost_estimate": position.entry_slippage_cost + abs(exit_fill - (position.stop_price if exit_reason == "stop_loss" else bar_close)) * position.qty,
                    "net_pnl": net_pnl,
                    "return_pct_equity": (net_pnl / max(position.risk_amount / (risk_per_trade_pct / 100.0), 1e-9)) * 100.0 if risk_per_trade_pct > 0 else pd.NA,
                    "exit_reason": exit_reason,
                    "bars_held": idx - position.entry_idx,
                    "session_tag": position.session_tag,
                    "daily_dd_at_entry": position.daily_dd_at_entry,
                    "total_dd_at_entry": position.total_dd_at_entry,
                }
            )
            open_positions.remove(position)

        new_positions: list[OpenPosition] = []

        # Entries
        trading_enabled = bool(state["trading_enabled_total"]) and bool(state["trading_enabled_today"])
        if not bool(state["trading_enabled_today"]) and not stop_after_daily:
            trading_enabled = bool(state["trading_enabled_total"])
        if idx in scheduled_entries and trading_enabled:
            for signal in scheduled_entries[idx]:
                if len(open_positions) >= max_simultaneous:
                    break
                side = int(signal["side"])
                raw_open = bar_open
                entry_price = _entry_fill(raw_open, side, slippage_bps)
                stop_price = float(signal["stop_price"])
                if side > 0 and stop_price >= entry_price:
                    continue
                if side < 0 and stop_price <= entry_price:
                    continue
                stop_distance = abs(entry_price - stop_price)
                if stop_distance <= 0.0:
                    continue
                base_equity = max(_mtm_equity(bar_close)[0], 0.0)
                risk_amount = base_equity * (risk_per_trade_pct / 100.0)
                if risk_amount <= 0.0:
                    continue
                qty = risk_amount / stop_distance
                max_notional = base_equity * max_leverage
                if entry_price > 0.0:
                    qty = min(qty, max_notional / entry_price)
                if qty <= 0.0:
                    continue

                planned_risk = qty * stop_distance
                if planned_risk > risk_amount * 1.0001:
                    continue
                if len(open_positions) >= max_simultaneous:
                    continue

                rr_value = None if pd.isna(signal.get("rr")) else float(signal.get("rr"))
                tp_value = None
                if signal.get("tp_mode") == "rr":
                    if rr_value is None:
                        continue
                    if side > 0:
                        tp_value = entry_price + rr_value * (entry_price - stop_price)
                    else:
                        tp_value = entry_price - rr_value * (stop_price - entry_price)
                elif signal.get("tp_mode") == "dynamic_current_vwap":
                    tp_value = None
                else:
                    tp_raw = signal.get("take_profit_price")
                    if tp_raw is not None and not pd.isna(tp_raw):
                        tp_value = float(tp_raw)

                entry_notional = entry_price * qty
                entry_fee = _fee(entry_notional, taker_fee_pct)
                cash -= entry_fee
                fees_paid += entry_fee
                entry_slip_cost = abs(entry_price - raw_open) * qty
                new_position = OpenPosition(
                        trade_id=trade_id,
                        strategy_name=str(signal.get("strategy_name", "unknown_strategy")),
                        symbol=str(data_cfg.get("symbol", "BTCUSDT")),
                        side=side,
                        entry_time=timestamp,
                        entry_idx=idx,
                        entry_price=entry_price,
                        stop_price=stop_price,
                        take_profit_price=tp_value,
                        qty=qty,
                        risk_amount=risk_amount,
                        planned_rr=rr_value,
                        session_tag=str(signal.get("session_tag", "")),
                        daily_dd_at_entry=float(state["daily_drawdown_pct"]),
                        total_dd_at_entry=float(state["total_drawdown_pct"]),
                        time_exit_utc=_parse_hhmm(signal.get("time_exit_utc")),
                        tp_mode=str(signal.get("tp_mode", "rr")),
                        entry_fee=entry_fee,
                        entry_slippage_cost=entry_slip_cost,
                        meta=signal.get("meta", {}) or {},
                    )
                open_positions.append(new_position)
                new_positions.append(new_position)
                trade_id += 1

        # Same-bar stop/TP for newly entered positions (entry at bar open).
        for position in list(new_positions):
            if position not in open_positions:
                continue
            exit_reason = None
            exit_fill = None
            tp_price = position.take_profit_price
            if position.tp_mode == "dynamic_current_vwap" and pd.notna(row.get("vwap")):
                tp_price = float(row["vwap"])

            if position.time_exit_utc is not None and timestamp.time() >= position.time_exit_utc:
                exit_reason = "time_exit"
                exit_fill = _market_exit_fill(bar_open, position.side, slippage_bps)
            elif position.side > 0:
                sl_hit = bar_low <= position.stop_price
                tp_hit = tp_price is not None and bar_high >= tp_price
                if sl_hit and tp_hit and conservative_sl_tp:
                    exit_reason = "stop_loss"
                    exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                elif sl_hit:
                    exit_reason = "stop_loss"
                    exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                elif tp_hit:
                    exit_reason = "take_profit"
                    exit_fill = _tp_exit_fill(position.side, float(tp_price), slippage_bps)
            else:
                sl_hit = bar_high >= position.stop_price
                tp_hit = tp_price is not None and bar_low <= tp_price
                if sl_hit and tp_hit and conservative_sl_tp:
                    exit_reason = "stop_loss"
                    exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                elif sl_hit:
                    exit_reason = "stop_loss"
                    exit_fill = _stop_exit_fill(position.side, position.stop_price, bar_open, slippage_bps, stop_extra_slippage_bps)
                elif tp_hit:
                    exit_reason = "take_profit"
                    exit_fill = _tp_exit_fill(position.side, float(tp_price), slippage_bps)

            if exit_reason is None or exit_fill is None:
                continue

            exit_notional = exit_fill * position.qty
            exit_fee = _fee(exit_notional, taker_fee_pct)
            gross_pnl = (exit_fill - position.entry_price) * position.qty * (1.0 if position.side > 0 else -1.0)
            net_pnl = gross_pnl - (position.entry_fee + exit_fee)
            cash += gross_pnl - exit_fee
            realized_pnl += net_pnl
            fees_paid += exit_fee
            trades.append(
                {
                    "trade_id": position.trade_id,
                    "strategy_name": position.strategy_name,
                    "symbol": position.symbol,
                    "side": "long" if position.side > 0 else "short",
                    "entry_time": position.entry_time,
                    "entry_price": position.entry_price,
                    "stop_price": position.stop_price,
                    "take_profit_price": position.take_profit_price,
                    "exit_time": timestamp,
                    "exit_price": exit_fill,
                    "qty": position.qty,
                    "notional": position.entry_price * position.qty,
                    "risk_amount": position.risk_amount,
                    "planned_rr": position.planned_rr,
                    "realized_rr": net_pnl / position.risk_amount if position.risk_amount > 0 else pd.NA,
                    "gross_pnl": gross_pnl,
                    "fees": position.entry_fee + exit_fee,
                    "slippage_cost_estimate": position.entry_slippage_cost + abs(exit_fill - (position.stop_price if exit_reason == "stop_loss" else bar_close)) * position.qty,
                    "net_pnl": net_pnl,
                    "return_pct_equity": (net_pnl / max(position.risk_amount / (risk_per_trade_pct / 100.0), 1e-9)) * 100.0 if risk_per_trade_pct > 0 else pd.NA,
                    "exit_reason": exit_reason,
                    "bars_held": idx - position.entry_idx,
                    "session_tag": position.session_tag,
                    "daily_dd_at_entry": position.daily_dd_at_entry,
                    "total_dd_at_entry": position.total_dd_at_entry,
                }
            )
            open_positions.remove(position)

        equity_now, unrealized_now = _mtm_equity(bar_close)
        state_after = prop_state.update(timestamp, equity_now)
        daily_rows.append(
            {
                "date": timestamp.floor("D"),
                "equity": equity_now,
                "daily_equity_peak": state_after["daily_equity_peak"],
                "daily_drawdown_pct": state_after["daily_drawdown_pct"],
                "drawdown_pct": state_after["total_drawdown_pct"],
                "trading_enabled_today": state_after["trading_enabled_today"],
                "trading_enabled_total": state_after["trading_enabled_total"],
            }
        )
        equity_rows.append(
            {
                "timestamp": timestamp,
                "equity": equity_now,
                "cash": cash,
                "open_positions": len(open_positions),
                "unrealized_pnl": unrealized_now,
                "realized_pnl": realized_pnl,
                "fees_paid": fees_paid,
                "drawdown_pct": state_after["total_drawdown_pct"],
                "daily_equity_peak": state_after["daily_equity_peak"],
                "daily_drawdown_pct": state_after["daily_drawdown_pct"],
                "trading_enabled_today": state_after["trading_enabled_today"],
                "trading_enabled_total": state_after["trading_enabled_total"],
            }
        )

    # close all at end
    if open_positions:
        last_row = bars_frame.iloc[-1]
        ts = pd.Timestamp(last_row["timestamp"])
        px = float(last_row["close"])
        for position in list(open_positions):
            exit_fill = _market_exit_fill(px, position.side, slippage_bps)
            exit_notional = exit_fill * position.qty
            exit_fee = _fee(exit_notional, taker_fee_pct)
            gross_pnl = (exit_fill - position.entry_price) * position.qty * (1.0 if position.side > 0 else -1.0)
            net_pnl = gross_pnl - (position.entry_fee + exit_fee)
            cash += gross_pnl - exit_fee
            realized_pnl += net_pnl
            fees_paid += exit_fee
            trades.append(
                {
                    "trade_id": position.trade_id,
                    "strategy_name": position.strategy_name,
                    "symbol": position.symbol,
                    "side": "long" if position.side > 0 else "short",
                    "entry_time": position.entry_time,
                    "entry_price": position.entry_price,
                    "stop_price": position.stop_price,
                    "take_profit_price": position.take_profit_price,
                    "exit_time": ts,
                    "exit_price": exit_fill,
                    "qty": position.qty,
                    "notional": position.entry_price * position.qty,
                    "risk_amount": position.risk_amount,
                    "planned_rr": position.planned_rr,
                    "realized_rr": net_pnl / position.risk_amount if position.risk_amount > 0 else pd.NA,
                    "gross_pnl": gross_pnl,
                    "fees": position.entry_fee + exit_fee,
                    "slippage_cost_estimate": position.entry_slippage_cost + abs(exit_fill - px) * position.qty,
                    "net_pnl": net_pnl,
                    "return_pct_equity": (net_pnl / max(position.risk_amount / (risk_per_trade_pct / 100.0), 1e-9)) * 100.0 if risk_per_trade_pct > 0 else pd.NA,
                    "exit_reason": "end_of_test",
                    "bars_held": len(bars_frame) - 1 - position.entry_idx,
                    "session_tag": position.session_tag,
                    "daily_dd_at_entry": position.daily_dd_at_entry,
                    "total_dd_at_entry": position.total_dd_at_entry,
                }
            )
            open_positions.remove(position)

    trades_df = pd.DataFrame(trades)
    equity_df = pd.DataFrame(equity_rows)
    daily_df = pd.DataFrame(daily_rows)
    if not daily_df.empty:
        daily_df = (
            daily_df.groupby("date", as_index=False)
            .agg(
                equity_close=("equity", "last"),
                equity_peak=("daily_equity_peak", "max"),
                daily_drawdown_pct=("daily_drawdown_pct", "max"),
                drawdown_pct=("drawdown_pct", "max"),
                trading_enabled_today=("trading_enabled_today", "last"),
                trading_enabled_total=("trading_enabled_total", "last"),
            )
            .sort_values("date")
            .reset_index(drop=True)
        )
    meta = {
        "daily_dd_stop_count": int(prop_state.daily_dd_stop_count),
        "total_dd_stop_triggered": bool(prop_state.total_dd_stop_triggered),
        "rule_events": rule_events,
    }
    return trades_df, equity_df, daily_df, meta
