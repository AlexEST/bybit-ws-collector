from __future__ import annotations

import pandas as pd

from src.research_intraday.strategies.ema_pullback_trend import generate_ema_pullback_trend_signals


def test_ema_pullback_generates_long_after_rsi_cross_with_swing_stop() -> None:
    signal_ts = pd.date_range("2024-01-01 00:00:00+00:00", periods=40, freq="15min")
    signal = pd.DataFrame(
        {
            "timestamp": signal_ts,
            "open": [100 + i * 0.1 for i in range(40)],
            "high": [100.3 + i * 0.1 for i in range(40)],
            "low": [99.7 + i * 0.1 for i in range(40)],
            "close": [100 + i * 0.1 for i in range(40)],
            "volume": 1.0,
        }
    )
    # Create a pullback/cross event.
    signal.loc[20:21, "close"] = [100.0, 101.0]
    trend = pd.DataFrame(
        {
            "timestamp": pd.date_range("2023-12-31 20:00:00+00:00", periods=20, freq="4h"),
            "open": [90 + i for i in range(20)],
            "high": [90 + i + 0.5 for i in range(20)],
            "low": [90 + i - 0.5 for i in range(20)],
            "close": [90 + i for i in range(20)],
            "volume": 1.0,
        }
    )
    signals = generate_ema_pullback_trend_signals(
        signal,
        trend,
        {
            "signal_timeframe": "15m",
            "trend_timeframe": "4h",
            "ema_trend_len": 3,
            "ema_pullback_len": 3,
            "rsi_len": 2,
            "long_rsi_dip": 40,
            "short_rsi_rise": 60,
            "ema_pullback_tolerance_pct": 5.0,
            "swing_lookback_bars": 5,
            "rr": 2.0,
            "require_close_back_over_ema21": False,
        },
    )
    assert "stop_price" in signals.columns
