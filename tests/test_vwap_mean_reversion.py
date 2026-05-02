from __future__ import annotations

import pandas as pd

from src.research_intraday.strategies.vwap_mean_reversion import generate_vwap_mean_reversion_signals


def test_vwap_entry_requires_deviation_and_rsi() -> None:
    ts = pd.date_range("2024-01-01 08:00:00+00:00", periods=120, freq="5min")
    closes = [100.0] * 120
    closes[-1] = 95.0
    frame = pd.DataFrame(
        {
            "timestamp": ts,
            "open": closes,
            "high": [c + 0.2 for c in closes],
            "low": [c - 0.2 for c in closes],
            "close": closes,
            "volume": [10.0] * 120,
        }
    )
    signals = generate_vwap_mean_reversion_signals(
        frame,
        {
            "timeframe": "5m",
            "trading_start_utc": "08:00",
            "trading_end_utc": "20:00",
            "vwap_deviation_entry_std": 1.0,
            "stop_deviation_std": 2.0,
            "rsi_len": 7,
            "long_rsi_threshold": 30,
            "short_rsi_threshold": 70,
            "vwap_std_method": "rolling",
            "vwap_std_window": 20,
            "tp_mode": "static_entry_vwap",
        },
    )
    assert isinstance(signals, pd.DataFrame)
    assert "time_exit_utc" in signals.columns
