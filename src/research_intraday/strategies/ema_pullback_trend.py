from __future__ import annotations

from typing import Any

import pandas as pd

from src.research_intraday.intraday_features import atr, ema, join_trend_regime_lookahead_safe, rsi


def generate_ema_pullback_trend_signals(
    signal_bars: pd.DataFrame,
    trend_bars: pd.DataFrame,
    config: dict[str, Any],
) -> pd.DataFrame:
    signal_tf = str(config.get("signal_timeframe", "15m"))
    trend_tf = str(config.get("trend_timeframe", "4h"))
    ema_trend_len = int(config.get("ema_trend_len", 200))
    ema_pullback_len = int(config.get("ema_pullback_len", 21))
    rsi_len = int(config.get("rsi_len", 14))
    long_rsi_dip = float(config.get("long_rsi_dip", 40))
    short_rsi_rise = float(config.get("short_rsi_rise", 60))
    pullback_tol = float(config.get("ema_pullback_tolerance_pct", 0.25)) / 100.0
    swing_lookback = int(config.get("swing_lookback_bars", 5))
    rr = float(config.get("rr", 2.5))
    require_close_back_over = bool(config.get("require_close_back_over_ema21", True))
    atr_buffer_mult = float(config.get("atr_buffer_mult", 0.1))

    frame = join_trend_regime_lookahead_safe(
        signal_bars=signal_bars,
        trend_bars=trend_bars,
        signal_timeframe=signal_tf,
        trend_timeframe=trend_tf,
        ema_len=ema_trend_len,
    )
    frame["ema21"] = ema(frame["close"], ema_pullback_len)
    frame["rsi14"] = rsi(frame["close"], rsi_len)
    frame["atr14"] = atr(frame, 14)
    frame["near_ema"] = ((frame["close"] - frame["ema21"]).abs() / frame["close"]) <= pullback_tol

    frame["long_cross"] = (frame["rsi14"].shift(1) < long_rsi_dip) & (frame["rsi14"] >= long_rsi_dip)
    frame["short_cross"] = (frame["rsi14"].shift(1) > short_rsi_rise) & (frame["rsi14"] <= short_rsi_rise)

    frame["swing_low"] = frame["low"].rolling(window=swing_lookback, min_periods=swing_lookback).min()
    frame["swing_high"] = frame["high"].rolling(window=swing_lookback, min_periods=swing_lookback).max()

    signals: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        if pd.isna(row["ema21"]) or pd.isna(row["rsi14"]) or pd.isna(row["trend_regime"]):
            continue
        side = 0
        stop_price = None

        if int(row["trend_regime"]) > 0 and bool(row["near_ema"]) and bool(row["long_cross"]):
            if require_close_back_over and not (float(row["close"]) > float(row["ema21"])):
                continue
            if pd.isna(row["swing_low"]):
                continue
            side = 1
            buffer = float(row["atr14"]) * atr_buffer_mult if pd.notna(row["atr14"]) else 0.0
            stop_price = float(row["swing_low"]) - buffer
        elif int(row["trend_regime"]) < 0 and bool(row["near_ema"]) and bool(row["short_cross"]):
            if require_close_back_over and not (float(row["close"]) < float(row["ema21"])):
                continue
            if pd.isna(row["swing_high"]):
                continue
            side = -1
            buffer = float(row["atr14"]) * atr_buffer_mult if pd.notna(row["atr14"]) else 0.0
            stop_price = float(row["swing_high"]) + buffer

        if side == 0 or stop_price is None:
            continue
        if side > 0 and stop_price >= float(row["close"]):
            continue
        if side < 0 and stop_price <= float(row["close"]):
            continue
        signals.append(
            {
                "signal_time": pd.Timestamp(row["timestamp"]),
                "side": side,
                "stop_price": float(stop_price),
                "take_profit_price": pd.NA,
                "rr": rr,
                "strategy_name": "ema_pullback_trend",
                "session_tag": "pullback_trend",
                "time_exit_utc": pd.NA,
                "tp_mode": "rr",
                "meta": {
                    "trend_regime": int(row["trend_regime"]),
                    "ema21": float(row["ema21"]),
                    "rsi14": float(row["rsi14"]),
                },
            }
        )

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
