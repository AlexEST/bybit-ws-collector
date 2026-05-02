from __future__ import annotations

from datetime import time
from typing import Any

import pandas as pd


def _parse_hhmm(value: str) -> time:
    hour, minute = value.split(":")
    return time(hour=int(hour), minute=int(minute))


def generate_asian_session_breakout_signals(bars: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    frame = bars.copy().sort_values("timestamp").reset_index(drop=True)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame["day"] = frame["timestamp"].dt.floor("D")
    frame["t"] = frame["timestamp"].dt.time

    asian_start = _parse_hhmm(config.get("asian_start_utc", "00:00"))
    asian_end = _parse_hhmm(config.get("asian_end_utc", "08:00"))
    breakout_start = _parse_hhmm(config.get("breakout_start_utc", "08:00"))
    breakout_end = _parse_hhmm(config.get("breakout_end_utc", "12:00"))

    min_range_pct = float(config.get("min_range_pct", 0.3))
    max_range_pct = float(config.get("max_range_pct", 2.0))
    rr = float(config.get("rr", 2.0))
    one_trade_per_day = bool(config.get("one_trade_per_day", True))
    max_trades_per_day = int(config.get("max_trades_per_day", 1))
    stop_distance_pct_max = float(config.get("stop_distance_pct_max", 2.5))
    stop_distance_pct_min = float(config.get("stop_distance_pct_min", 0.2))
    reference_price = str(config.get("reference_price", "asian_close"))

    signals: list[dict[str, Any]] = []
    for day, day_frame in frame.groupby("day", sort=True):
        asian = day_frame[(day_frame["t"] >= asian_start) & (day_frame["t"] < asian_end)]
        if asian.empty:
            continue
        asian_high = float(asian["high"].max())
        asian_low = float(asian["low"].min())
        asian_close = float(asian["close"].iloc[-1])
        range_value = asian_high - asian_low
        if range_value <= 0.0:
            continue
        if reference_price == "asian_close":
            ref_price = asian_close
        else:
            break_row = day_frame[day_frame["t"] >= breakout_start]
            if break_row.empty:
                continue
            ref_price = float(break_row["open"].iloc[0])
        range_pct = (range_value / ref_price) * 100.0 if ref_price > 0 else 0.0
        if range_pct < min_range_pct or range_pct > max_range_pct:
            continue

        breakout = day_frame[(day_frame["t"] >= breakout_start) & (day_frame["t"] < breakout_end)]
        if breakout.empty:
            continue
        taken = 0
        for _, row in breakout.iterrows():
            side = 0
            stop_price = None
            if float(row["close"]) > asian_high:
                side = 1
                stop_price = asian_low
            elif float(row["close"]) < asian_low:
                side = -1
                stop_price = asian_high
            if side == 0 or stop_price is None:
                continue
            stop_distance_pct = abs(float(row["close"]) - stop_price) / float(row["close"]) * 100.0
            if stop_distance_pct > stop_distance_pct_max or stop_distance_pct < stop_distance_pct_min:
                continue
            signals.append(
                {
                    "signal_time": pd.Timestamp(row["timestamp"]),
                    "side": side,
                    "stop_price": float(stop_price),
                    "take_profit_price": pd.NA,
                    "rr": rr,
                    "strategy_name": "asian_session_breakout",
                    "session_tag": "london_breakout",
                    "time_exit_utc": pd.NA,
                    "tp_mode": "rr",
                    "meta": {"asian_high": asian_high, "asian_low": asian_low, "asian_range_pct": range_pct},
                }
            )
            taken += 1
            if one_trade_per_day and taken >= 1:
                break
            if taken >= max_trades_per_day:
                break

    out = pd.DataFrame(signals)
    if out.empty:
        return pd.DataFrame(
            columns=[
                "signal_time",
                "side",
                "stop_price",
                "take_profit_price",
                "rr",
                "strategy_name",
                "session_tag",
                "time_exit_utc",
                "tp_mode",
                "meta",
            ]
        )
    return out.sort_values("signal_time").reset_index(drop=True)
