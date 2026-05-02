from __future__ import annotations

import pandas as pd

from src.research_intraday.strategies.asian_session_breakout import generate_asian_session_breakout_signals


def test_asian_range_uses_only_0000_0800_and_stop_on_opposite_side() -> None:
    ts = pd.date_range("2024-01-01 00:00:00+00:00", periods=40, freq="15min")
    df = pd.DataFrame(
        {
            "timestamp": ts,
            "open": 100.0,
            "high": 100.5,
            "low": 99.5,
            "close": 100.0,
            "volume": 1.0,
        }
    )
    # Define asian range high/low and breakout after 08:00.
    df.loc[df["timestamp"] == pd.Timestamp("2024-01-01 07:45:00+00:00"), "high"] = 101.0
    df.loc[df["timestamp"] == pd.Timestamp("2024-01-01 07:45:00+00:00"), "low"] = 99.0
    df.loc[df["timestamp"] == pd.Timestamp("2024-01-01 08:15:00+00:00"), "close"] = 101.5

    signals = generate_asian_session_breakout_signals(
        df,
        {
            "asian_start_utc": "00:00",
            "asian_end_utc": "08:00",
            "breakout_start_utc": "08:00",
            "breakout_end_utc": "12:00",
            "min_range_pct": 0.1,
            "max_range_pct": 5.0,
            "rr": 2.0,
            "one_trade_per_day": True,
        },
    )
    assert len(signals) == 1
    sig = signals.iloc[0]
    assert sig["signal_time"] == pd.Timestamp("2024-01-01 08:15:00+00:00")
    assert sig["side"] == 1
    assert sig["stop_price"] == 99.0
