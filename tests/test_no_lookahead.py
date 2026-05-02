from __future__ import annotations

import pandas as pd

from src.strategies.donchian_trend import DonchianTrendConfig, prepare_strategy_frame


def test_daily_regime_arrives_only_after_daily_close() -> None:
    open_times = pd.date_range("2024-01-01", periods=18, freq="4h", tz="UTC")
    close_values = [
        100,
        100,
        100,
        100,
        100,
        100,
        90,
        90,
        90,
        90,
        90,
        200,
        210,
        210,
        210,
        210,
        210,
        210,
    ]
    bars = pd.DataFrame(
        {
            "open_time": open_times,
            "close_time": open_times + pd.Timedelta(hours=4) - pd.Timedelta(milliseconds=1),
            "open": close_values,
            "high": [value + 1 for value in close_values],
            "low": [value - 1 for value in close_values],
            "close": close_values,
            "volume": 1.0,
            "quote_asset_volume": 1.0,
            "number_of_trades": 1,
            "taker_buy_base_volume": 1.0,
            "taker_buy_quote_volume": 1.0,
        }
    )

    frame = prepare_strategy_frame(
        bars=bars,
        base_timeframe="4h",
        config=DonchianTrendConfig(
            regime_timeframe="1d",
            regime_ma_window=2,
            donchian_window=2,
            atr_window=2,
            atr_multiplier=2.0,
        ),
    )

    before_daily_close = frame[frame["open_time"] < pd.Timestamp("2024-01-03 00:00:00", tz="UTC")]
    after_daily_close = frame[frame["open_time"] >= pd.Timestamp("2024-01-03 00:00:00", tz="UTC")]

    assert (before_daily_close["regime_state"] <= 0).all()
    assert (after_daily_close["regime_state"] >= 0).all()
