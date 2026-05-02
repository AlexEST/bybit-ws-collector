from __future__ import annotations

from datetime import time
from typing import Any

import numpy as np
import pandas as pd


def _parse_hhmm(value: str) -> time:
    hour, minute = value.split(":")
    return time(hour=int(hour), minute=int(minute))


def _daily_atr_percentile(
    frame: pd.DataFrame,
    lookback_days: int,
) -> pd.Series:
    daily = (
        frame.groupby("day")
        .agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
        .sort_index()
    )
    prev_close = daily["close"].shift(1)
    true_range = pd.concat(
        [
            daily["high"] - daily["low"],
            (daily["high"] - prev_close).abs(),
            (daily["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    daily_atr = true_range.ewm(alpha=1.0 / max(int(lookback_days), 2), adjust=False, min_periods=2).mean()
    daily_atr_prev = daily_atr.shift(1)

    def _rank(window: pd.Series) -> float:
        if len(window) < 2 or pd.isna(window.iloc[-1]):
            return float("nan")
        current = window.iloc[-1]
        prior = window.iloc[:-1].dropna()
        if prior.empty:
            return float("nan")
        return float((prior < current).sum()) / float(len(prior))

    rolling = daily_atr_prev.rolling(window=lookback_days, min_periods=max(5, lookback_days // 4))
    percentile = rolling.apply(_rank, raw=False)
    percentile.name = "atr_percentile"
    return percentile


def generate_orb_breakout_signals(bars: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    frame = bars.copy().sort_values("timestamp").reset_index(drop=True)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame["day"] = frame["timestamp"].dt.floor("D")
    frame["t"] = frame["timestamp"].dt.time

    or_start = _parse_hhmm(config.get("or_start_utc", "13:30"))
    or_end = _parse_hhmm(config.get("or_end_utc", "14:00"))
    breakout_end = _parse_hhmm(config.get("breakout_end_utc", "20:00"))

    min_range_pct = float(config.get("min_range_pct", 0.10))
    max_range_pct = float(config.get("max_range_pct", 1.50))
    rr = float(config.get("rr", 2.0))
    one_trade_per_day = bool(config.get("one_trade_per_day", True))
    max_trades_per_day = int(config.get("max_trades_per_day", 1))
    stop_distance_pct_max = float(config.get("stop_distance_pct_max", 2.0))
    stop_distance_pct_min = float(config.get("stop_distance_pct_min", 0.10))
    reference_price = str(config.get("reference_price", "or_close"))
    session_tag = str(config.get("session_tag", "ny_orb"))

    atr_filter_cfg = config.get("atr_filter") or {}
    atr_filter_enabled = bool(atr_filter_cfg.get("enabled", False))
    atr_lookback_days = int(atr_filter_cfg.get("lookback_days", 60))
    atr_min_pct = float(atr_filter_cfg.get("min_percentile", 0.30))
    atr_max_pct = float(atr_filter_cfg.get("max_percentile", 0.95))

    if atr_filter_enabled:
        percentile_series = _daily_atr_percentile(frame, atr_lookback_days)
        atr_pct_by_day = percentile_series.to_dict()
    else:
        atr_pct_by_day = {}

    signals: list[dict[str, Any]] = []
    for day, day_frame in frame.groupby("day", sort=True):
        if atr_filter_enabled:
            pct = atr_pct_by_day.get(day, np.nan)
            if pd.isna(pct):
                continue
            if pct < atr_min_pct or pct > atr_max_pct:
                continue

        opening = day_frame[(day_frame["t"] >= or_start) & (day_frame["t"] < or_end)]
        if opening.empty:
            continue
        or_high = float(opening["high"].max())
        or_low = float(opening["low"].min())
        or_close = float(opening["close"].iloc[-1])
        range_value = or_high - or_low
        if range_value <= 0.0:
            continue
        if reference_price == "or_close":
            ref_price = or_close
        else:
            break_row = day_frame[day_frame["t"] >= or_end]
            if break_row.empty:
                continue
            ref_price = float(break_row["open"].iloc[0])
        range_pct = (range_value / ref_price) * 100.0 if ref_price > 0 else 0.0
        if range_pct < min_range_pct or range_pct > max_range_pct:
            continue

        breakout = day_frame[(day_frame["t"] >= or_end) & (day_frame["t"] < breakout_end)]
        if breakout.empty:
            continue
        taken = 0
        for _, row in breakout.iterrows():
            side = 0
            stop_price = None
            close = float(row["close"])
            if close > or_high:
                side = 1
                stop_price = or_low
            elif close < or_low:
                side = -1
                stop_price = or_high
            if side == 0 or stop_price is None:
                continue
            stop_distance_pct = abs(close - stop_price) / close * 100.0
            if stop_distance_pct > stop_distance_pct_max or stop_distance_pct < stop_distance_pct_min:
                continue
            meta = {"or_high": or_high, "or_low": or_low, "or_range_pct": range_pct}
            if atr_filter_enabled:
                meta["atr_percentile"] = float(atr_pct_by_day.get(day, float("nan")))
            signals.append(
                {
                    "signal_time": pd.Timestamp(row["timestamp"]),
                    "side": side,
                    "stop_price": float(stop_price),
                    "take_profit_price": pd.NA,
                    "rr": rr,
                    "strategy_name": "orb_breakout",
                    "session_tag": session_tag,
                    "time_exit_utc": pd.NA,
                    "tp_mode": "rr",
                    "meta": meta,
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
