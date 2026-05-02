from __future__ import annotations

import pandas as pd

from src.research_intraday.strategies.orb_breakout import generate_orb_breakout_signals


def _build_day(date: str, or_high: float, or_low: float, breakout_close: float) -> pd.DataFrame:
    ts = pd.date_range(f"{date} 00:00:00+00:00", periods=96, freq="15min")
    frame = pd.DataFrame(
        {
            "timestamp": ts,
            "open": 100.0,
            "high": 100.5,
            "low": 99.5,
            "close": 100.0,
            "volume": 1.0,
        }
    )
    or_mask = (frame["timestamp"].dt.time >= pd.Timestamp("13:30").time()) & (frame["timestamp"].dt.time < pd.Timestamp("14:00").time())
    frame.loc[or_mask, "high"] = or_high
    frame.loc[or_mask, "low"] = or_low
    frame.loc[or_mask, "close"] = (or_high + or_low) / 2.0
    breakout_idx = frame["timestamp"] == pd.Timestamp(f"{date} 14:15:00+00:00")
    frame.loc[breakout_idx, "close"] = breakout_close
    frame.loc[breakout_idx, "high"] = max(breakout_close, frame.loc[breakout_idx, "high"].iloc[0])
    return frame


_LOOSE_BOUNDS = {
    "min_range_pct": 0.10,
    "max_range_pct": 5.0,
    "stop_distance_pct_min": 0.05,
    "stop_distance_pct_max": 5.0,
    "rr": 2.0,
    "atr_filter": {"enabled": False},
}


def test_orb_long_breakout_with_or_low_stop_and_one_trade_per_day() -> None:
    df = _build_day("2024-01-02", or_high=101.0, or_low=99.0, breakout_close=101.5)
    signals = generate_orb_breakout_signals(
        df,
        {
            "or_start_utc": "13:30",
            "or_end_utc": "14:00",
            "breakout_end_utc": "20:00",
            "one_trade_per_day": True,
            **_LOOSE_BOUNDS,
        },
    )
    assert len(signals) == 1
    sig = signals.iloc[0]
    assert sig["side"] == 1
    assert sig["stop_price"] == 99.0
    assert sig["signal_time"] == pd.Timestamp("2024-01-02 14:15:00+00:00")
    assert sig["strategy_name"] == "orb_breakout"


def test_orb_short_breakout_with_or_high_stop() -> None:
    df = _build_day("2024-01-02", or_high=101.0, or_low=99.0, breakout_close=98.5)
    signals = generate_orb_breakout_signals(
        df,
        {
            "or_start_utc": "13:30",
            "or_end_utc": "14:00",
            "breakout_end_utc": "20:00",
            **_LOOSE_BOUNDS,
        },
    )
    assert len(signals) == 1
    sig = signals.iloc[0]
    assert sig["side"] == -1
    assert sig["stop_price"] == 101.0


def test_orb_atr_percentile_filter_blocks_low_volatility_day() -> None:
    days = []
    for offset in range(80):
        date = (pd.Timestamp("2024-01-01") + pd.Timedelta(days=offset)).strftime("%Y-%m-%d")
        if offset < 78:
            days.append(_build_day(date, or_high=100.5, or_low=99.5, breakout_close=100.0))
        else:
            days.append(_build_day(date, or_high=102.0, or_low=98.0, breakout_close=102.5))
    df = pd.concat(days, ignore_index=True)

    signals_with_filter = generate_orb_breakout_signals(
        df,
        {
            "or_start_utc": "13:30",
            "or_end_utc": "14:00",
            "breakout_end_utc": "20:00",
            "min_range_pct": 0.05,
            "max_range_pct": 10.0,
            "stop_distance_pct_min": 0.05,
            "stop_distance_pct_max": 10.0,
            "rr": 2.0,
            "atr_filter": {
                "enabled": True,
                "lookback_days": 60,
                "min_percentile": 0.95,
                "max_percentile": 1.00,
            },
        },
    )
    high_vol_dates = signals_with_filter["signal_time"].dt.floor("D").unique()
    # Filter is no-lookahead: uses shifted (yesterday's) daily ATR percentile.
    # First high-vol day is filtered; second is admitted because yesterday now reads as 100th percentile.
    expected_admitted_day = pd.Timestamp("2024-03-20", tz="UTC").floor("D")
    assert expected_admitted_day in set(high_vol_dates)
    assert len(high_vol_dates) <= 2


def test_orb_no_lookahead_uses_only_or_window_for_levels() -> None:
    df = _build_day("2024-01-02", or_high=101.0, or_low=99.0, breakout_close=101.5)
    later_idx = df["timestamp"] == pd.Timestamp("2024-01-02 16:00:00+00:00")
    df.loc[later_idx, "high"] = 200.0
    df.loc[later_idx, "low"] = 50.0

    signals = generate_orb_breakout_signals(
        df,
        {
            "or_start_utc": "13:30",
            "or_end_utc": "14:00",
            "breakout_end_utc": "20:00",
            **_LOOSE_BOUNDS,
        },
    )
    assert len(signals) == 1
    assert signals.iloc[0]["stop_price"] == 99.0
