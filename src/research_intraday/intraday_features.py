from __future__ import annotations

import numpy as np
import pandas as pd

from src.research_intraday.intraday_storage import timeframe_to_delta


def ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(span=length, adjust=False, min_periods=length).mean()


def rsi(series: pd.Series, length: int) -> pd.Series:
    delta = series.diff()
    gains = delta.clip(lower=0.0)
    losses = -delta.clip(upper=0.0)
    avg_gain = gains.ewm(alpha=1 / length, adjust=False, min_periods=length).mean()
    avg_loss = losses.ewm(alpha=1 / length, adjust=False, min_periods=length).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    out = 100.0 - (100.0 / (1.0 + rs))
    return out


def atr(frame: pd.DataFrame, length: int) -> pd.Series:
    prev_close = frame["close"].shift(1)
    true_range = pd.concat(
        [
            frame["high"] - frame["low"],
            (frame["high"] - prev_close).abs(),
            (frame["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return true_range.ewm(alpha=1 / length, adjust=False, min_periods=length).mean()


def add_daily_vwap(frame: pd.DataFrame) -> pd.DataFrame:
    bars = frame.copy()
    bars["timestamp"] = pd.to_datetime(bars["timestamp"], utc=True, format="mixed")
    bars["day"] = bars["timestamp"].dt.floor("D")
    typical = (bars["high"] + bars["low"] + bars["close"]) / 3.0
    bars["tpv"] = typical * bars["volume"]
    bars["cum_tpv"] = bars.groupby("day")["tpv"].cumsum()
    bars["cum_vol"] = bars.groupby("day")["volume"].cumsum()
    bars["vwap"] = bars["cum_tpv"] / bars["cum_vol"].replace(0.0, np.nan)
    bars = bars.drop(columns=["tpv", "cum_tpv", "cum_vol"])
    return bars


def add_vwap_std(frame: pd.DataFrame, method: str, window: int) -> pd.DataFrame:
    bars = frame.copy()
    bars["vwap_dev"] = bars["close"] - bars["vwap"]
    if method == "rolling":
        bars["vwap_std"] = bars["vwap_dev"].rolling(window=window, min_periods=max(10, window // 3)).std(ddof=0)
    elif method == "cumulative":
        bars["day"] = bars["timestamp"].dt.floor("D")
        bars["vwap_std"] = bars.groupby("day")["vwap_dev"].expanding().std(ddof=0).reset_index(level=0, drop=True)
        bars = bars.drop(columns=["day"])
    else:
        raise ValueError(f"Unsupported vwap_std_method: {method}")
    return bars


def join_trend_regime_lookahead_safe(
    *,
    signal_bars: pd.DataFrame,
    trend_bars: pd.DataFrame,
    signal_timeframe: str,
    trend_timeframe: str,
    ema_len: int,
) -> pd.DataFrame:
    out = signal_bars.copy().sort_values("timestamp").reset_index(drop=True)
    trend = trend_bars.copy().sort_values("timestamp").reset_index(drop=True)
    out["timestamp"] = pd.to_datetime(out["timestamp"], utc=True, format="mixed")
    trend["timestamp"] = pd.to_datetime(trend["timestamp"], utc=True, format="mixed")

    trend["trend_ema"] = ema(trend["close"], ema_len)
    trend["trend_regime"] = np.select(
        [trend["close"] > trend["trend_ema"], trend["close"] < trend["trend_ema"]],
        [1, -1],
        default=0,
    )
    trend_close_delta = timeframe_to_delta(trend_timeframe)
    signal_close_delta = timeframe_to_delta(signal_timeframe)
    trend["trend_effective_time"] = trend["timestamp"] + trend_close_delta
    out["signal_effective_time"] = out["timestamp"] + signal_close_delta

    merged = pd.merge_asof(
        out.sort_values("signal_effective_time"),
        trend[["trend_effective_time", "close", "trend_ema", "trend_regime"]].rename(columns={"close": "trend_close"}),
        left_on="signal_effective_time",
        right_on="trend_effective_time",
        direction="backward",
    )
    merged = merged.drop(columns=["trend_effective_time", "signal_effective_time"])
    return merged
