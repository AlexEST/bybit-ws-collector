from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features.indicators import regime_filter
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


def _random_walk_bars(periods: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    open_times = pd.date_range("2024-01-01", periods=periods, freq="4h", tz="UTC")
    close = 100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.02, periods)))
    open_ = np.concatenate([[100.0], close[:-1]])
    return pd.DataFrame(
        {
            "open_time": open_times,
            "open": open_,
            "high": np.maximum(open_, close) * 1.005,
            "low": np.minimum(open_, close) * 0.995,
            "close": close,
            "volume": 1.0,
        }
    )


@pytest.mark.parametrize("cut_index", range(120, 132))
def test_decision_inputs_ignore_bars_that_have_not_closed(cut_index: int) -> None:
    """Twelve consecutive 4h cuts cover every intraday position of the daily regime bar."""
    config = DonchianTrendConfig(regime_ma_window=5, donchian_window=10, atr_window=5)
    bars = _random_walk_bars(periods=160, seed=7)
    altered_future = bars.copy()
    price_columns = ["open", "high", "low", "close"]
    altered_future.loc[cut_index:, price_columns] = bars.loc[cut_index:, price_columns] * 3.0

    decision_columns = ["atr_lagged", "donchian_upper", "donchian_lower", "regime_close", "regime_ma", "regime_state"]
    original = prepare_strategy_frame(bars, "4h", config).loc[cut_index, decision_columns]
    with_altered_future = prepare_strategy_frame(altered_future, "4h", config).loc[cut_index, decision_columns]

    pd.testing.assert_series_equal(original, with_altered_future)


def test_daily_regime_uses_the_close_printed_at_its_effective_time() -> None:
    bars = _random_walk_bars(periods=60, seed=11)
    regime = regime_filter(bars, base_timeframe="4h", regime_timeframe="1d", ma_window=2)
    close_by_close_time = bars.set_index(bars["open_time"] + pd.Timedelta(hours=4))["close"]

    known_close = close_by_close_time.reindex(regime["effective_time"]).to_numpy()

    np.testing.assert_allclose(regime["regime_close"].to_numpy(), known_close)
