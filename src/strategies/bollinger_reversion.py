"""Bollinger Band mean-reversion strategy.

PRE-REGISTERED parameters (committed 2026-05-04 BEFORE any data inspection):
- BB period: 20, std multiplier: 2.0
- ATR period: 14, multiplier for stop: 2.0
- Entry: prev close outside BB band, current close crosses back inside.
- Exit: price reaches middle band (SMA20).
- Stop loss: 2.0 × ATR(14, lagged) from entry — fixed, NOT trailing.
- No regime filter.

No-lookahead: BB and ATR are computed from prev-bar values (lagged 1 bar).
Entry/exit signals at bar T use information available at bar T close.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BollingerReversionConfig:
    bb_window: int = 20
    bb_std_mult: float = 2.0
    atr_window: int = 14
    atr_stop_mult: float = 2.0
    direction: str = "both"  # "both", "long_only", "short_only"


def prepare_br_frame(bars: pd.DataFrame, config: BollingerReversionConfig) -> pd.DataFrame:
    """Compute Bollinger bands + ATR with strict no-lookahead.

    Output columns added: sma_lagged, bb_upper_lagged, bb_lower_lagged, atr_lagged.
    All "_lagged" columns reflect values computed from bars with index <= T-1
    when used to make a decision at bar T. This means at bar T:
      - sma_lagged = SMA20 computed over closes [T-20, T-1]
      - bb_upper_lagged = sma_lagged + std_mult * std20_lagged
      - atr_lagged = ATR over [T-14, T-1]
    """
    frame = bars.copy().sort_values("open_time").reset_index(drop=True)
    frame["sma"] = frame["close"].rolling(window=config.bb_window, min_periods=config.bb_window).mean()
    frame["std"] = frame["close"].rolling(window=config.bb_window, min_periods=config.bb_window).std(ddof=0)
    frame["bb_upper"] = frame["sma"] + config.bb_std_mult * frame["std"]
    frame["bb_lower"] = frame["sma"] - config.bb_std_mult * frame["std"]
    frame["sma_lagged"] = frame["sma"].shift(1)
    frame["bb_upper_lagged"] = frame["bb_upper"].shift(1)
    frame["bb_lower_lagged"] = frame["bb_lower"].shift(1)
    high = frame["high"]
    low = frame["low"]
    close_prev = frame["close"].shift(1)
    true_range = pd.concat(
        [high - low, (high - close_prev).abs(), (low - close_prev).abs()],
        axis=1,
    ).max(axis=1)
    atr_full = true_range.ewm(alpha=1.0 / config.atr_window, adjust=False, min_periods=config.atr_window).mean()
    frame["atr_lagged"] = atr_full.shift(1)
    return frame


def signal_at(
    current: pd.Series,
    previous: pd.Series,
    config: BollingerReversionConfig,
) -> int:
    """Return entry signal at current bar:
       1 = long entry (price crossed back above lower band)
      -1 = short entry (price crossed back below upper band)
       0 = no signal
    """
    if pd.isna(current.get("bb_lower_lagged")) or pd.isna(current.get("bb_upper_lagged")):
        return 0
    if previous is None or pd.isna(previous.get("close")):
        return 0
    prev_close = float(previous["close"])
    cur_close = float(current["close"])
    bb_lower = float(current["bb_lower_lagged"])
    bb_upper = float(current["bb_upper_lagged"])
    if config.direction in {"both", "long_only"}:
        if prev_close < bb_lower and cur_close > bb_lower:
            return 1
    if config.direction in {"both", "short_only"}:
        if prev_close > bb_upper and cur_close < bb_upper:
            return -1
    return 0


def should_exit(current: pd.Series, side: int) -> bool:
    """Mean-reversion exit when price reaches middle band (SMA20-lagged)."""
    sma = current.get("sma_lagged")
    if pd.isna(sma):
        return False
    cur_close = float(current["close"])
    if side > 0 and cur_close >= float(sma):
        return True
    if side < 0 and cur_close <= float(sma):
        return True
    return False


def initial_stop(entry_price: float, side: int, atr_value: float | None, config: BollingerReversionConfig) -> float | None:
    if atr_value is None or pd.isna(atr_value) or atr_value <= 0:
        return None
    distance = atr_value * config.atr_stop_mult
    if side > 0:
        return entry_price - distance
    return entry_price + distance
