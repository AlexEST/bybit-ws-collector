from __future__ import annotations

import pandas as pd

from src.research_intraday.intraday_features import add_daily_vwap, join_trend_regime_lookahead_safe


def test_daily_vwap_resets_each_day() -> None:
    ts = pd.date_range("2024-01-01 00:00:00+00:00", periods=4, freq="12h")
    frame = pd.DataFrame(
        {
            "timestamp": ts,
            "open": [100, 101, 102, 103],
            "high": [101, 102, 103, 104],
            "low": [99, 100, 101, 102],
            "close": [100, 101, 102, 103],
            "volume": [10, 10, 10, 10],
        }
    )
    out = add_daily_vwap(frame)
    assert out.iloc[0]["vwap"] == 100.0
    assert out.iloc[2]["vwap"] == 102.0


def test_trend_filter_is_lookahead_safe() -> None:
    signal_ts = pd.date_range("2024-01-01 03:45:00+00:00", periods=2, freq="15min")
    signal = pd.DataFrame(
        {
            "timestamp": signal_ts,
            "open": [100, 101],
            "high": [101, 102],
            "low": [99, 100],
            "close": [100, 101],
            "volume": [1, 1],
        }
    )
    trend = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2024-01-01 00:00:00+00:00", "2024-01-01 04:00:00+00:00"], utc=True),
            "open": [95, 105],
            "high": [96, 106],
            "low": [94, 104],
            "close": [95, 105],
            "volume": [1, 1],
        }
    )
    out = join_trend_regime_lookahead_safe(
        signal_bars=signal,
        trend_bars=trend,
        signal_timeframe="15m",
        trend_timeframe="4h",
        ema_len=1,
    )
    # First 15m bar should only see first 4h bar as closed context.
    assert out.iloc[0]["trend_close"] == 95
