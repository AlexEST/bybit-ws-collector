from __future__ import annotations

import numpy as np
import pandas as pd


TIMEFRAME_TO_FREQ = {
    "1h": "1h",
    "2h": "2h",
    "4h": "4h",
    "8h": "8h",
    "12h": "12h",
    "1d": "1D",
}

TIMEFRAME_TO_DELTA = {
    "1h": pd.Timedelta(hours=1),
    "2h": pd.Timedelta(hours=2),
    "4h": pd.Timedelta(hours=4),
    "8h": pd.Timedelta(hours=8),
    "12h": pd.Timedelta(hours=12),
    "1d": pd.Timedelta(days=1),
}


def sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window=window, min_periods=window).mean()


def atr(high: pd.Series, low: pd.Series, close: pd.Series, window: int) -> pd.Series:
    previous_close = close.shift(1)
    true_range = pd.concat(
        [
            high - low,
            (high - previous_close).abs(),
            (low - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return true_range.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()


def donchian_channel(high: pd.Series, low: pd.Series, window: int) -> tuple[pd.Series, pd.Series]:
    upper = high.rolling(window=window, min_periods=window).max().shift(1)
    lower = low.rolling(window=window, min_periods=window).min().shift(1)
    return upper, lower


def resample_ohlcv_from_close_time(
    bars: pd.DataFrame,
    regime_timeframe: str,
    base_timeframe: str,
) -> pd.DataFrame:
    if regime_timeframe not in TIMEFRAME_TO_FREQ:
        raise ValueError(f"Unsupported regime timeframe: {regime_timeframe}")
    if base_timeframe not in TIMEFRAME_TO_DELTA:
        raise ValueError(f"Unsupported base timeframe: {base_timeframe}")

    frame = bars.copy()
    frame["bar_close_time"] = frame["open_time"] + TIMEFRAME_TO_DELTA[base_timeframe]
    resampled = (
        frame.set_index("bar_close_time")
        # Bars are keyed by close time, so a period owns (start, end] and is only known at its end.
        # The pandas default (left/left) stamps it with its start and leaks up to one period of future closes.
        .resample(TIMEFRAME_TO_FREQ[regime_timeframe], closed="right", label="right")
        .agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
                "volume": "sum",
            }
        )
        .dropna()
        .reset_index()
        .rename(columns={"bar_close_time": "effective_time"})
    )
    return resampled


def regime_filter(
    bars: pd.DataFrame,
    base_timeframe: str,
    regime_timeframe: str,
    ma_window: int,
) -> pd.DataFrame:
    higher_tf = resample_ohlcv_from_close_time(
        bars=bars,
        regime_timeframe=regime_timeframe,
        base_timeframe=base_timeframe,
    )
    higher_tf["regime_ma"] = sma(higher_tf["close"], ma_window)
    higher_tf["regime_state"] = np.select(
        [
            higher_tf["close"] > higher_tf["regime_ma"],
            higher_tf["close"] < higher_tf["regime_ma"],
        ],
        [1, -1],
        default=0,
    )
    higher_tf = higher_tf.rename(columns={"close": "regime_close"})
    return higher_tf[["effective_time", "regime_close", "regime_ma", "regime_state"]]
