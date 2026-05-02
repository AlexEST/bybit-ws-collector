from __future__ import annotations

from datetime import time
from typing import Any

import pandas as pd

from src.research_intraday.intraday_features import add_daily_vwap, add_vwap_std, rsi


def _parse_hhmm(value: str) -> time:
    hour, minute = value.split(":")
    return time(hour=int(hour), minute=int(minute))


def generate_vwap_mean_reversion_signals(bars: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    timeframe = str(config.get("timeframe", "5m"))
    trading_start = _parse_hhmm(config.get("trading_start_utc", "08:00"))
    trading_end = _parse_hhmm(config.get("trading_end_utc", "20:00"))
    time_exit = str(config.get("time_exit_utc", "20:00"))
    entry_std = float(config.get("vwap_deviation_entry_std", 1.5))
    stop_std = float(config.get("stop_deviation_std", 2.0))
    rsi_len = int(config.get("rsi_len", 7))
    long_rsi = float(config.get("long_rsi_threshold", 25))
    short_rsi = float(config.get("short_rsi_threshold", 75))
    std_method = str(config.get("vwap_std_method", "rolling"))
    std_window = int(config.get("vwap_std_window", 60))
    tp_mode = str(config.get("tp_mode", "static_entry_vwap"))
    max_trades_per_day = int(config.get("max_trades_per_day", 2))

    frame = bars.copy().sort_values("timestamp").reset_index(drop=True)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame = add_daily_vwap(frame)
    frame = add_vwap_std(frame, std_method, std_window)
    frame["rsi"] = rsi(frame["close"], rsi_len)
    frame["day"] = frame["timestamp"].dt.floor("D")
    frame["t"] = frame["timestamp"].dt.time

    signals: list[dict[str, Any]] = []
    for day, day_frame in frame.groupby("day", sort=True):
        taken = 0
        for _, row in day_frame.iterrows():
            if taken >= max_trades_per_day:
                break
            if not (trading_start <= row["t"] < trading_end):
                continue
            if pd.isna(row["vwap"]) or pd.isna(row["vwap_std"]) or pd.isna(row["rsi"]):
                continue
            if float(row["vwap_std"]) <= 0.0:
                continue
            deviation = (float(row["close"]) - float(row["vwap"])) / float(row["vwap_std"])
            side = 0
            if deviation <= -entry_std and float(row["rsi"]) < long_rsi:
                side = 1
            elif deviation >= entry_std and float(row["rsi"]) > short_rsi:
                side = -1
            if side == 0:
                continue

            if side > 0:
                stop_price = float(row["vwap"]) - stop_std * float(row["vwap_std"])
                if stop_price >= float(row["close"]):
                    continue
            else:
                stop_price = float(row["vwap"]) + stop_std * float(row["vwap_std"])
                if stop_price <= float(row["close"]):
                    continue

            tp_price = float(row["vwap"]) if tp_mode == "static_entry_vwap" else pd.NA
            signals.append(
                {
                    "signal_time": pd.Timestamp(row["timestamp"]),
                    "side": side,
                    "stop_price": float(stop_price),
                    "take_profit_price": tp_price,
                    "rr": pd.NA,
                    "strategy_name": "vwap_mean_reversion",
                    "session_tag": "us_session_mr",
                    "time_exit_utc": time_exit,
                    "tp_mode": tp_mode,
                    "meta": {"vwap_entry": float(row["vwap"]), "vwap_std_entry": float(row["vwap_std"]), "timeframe": timeframe},
                }
            )
            taken += 1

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
