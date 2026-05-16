from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.strategies.bollinger_reversion import (
    BollingerReversionConfig,
    initial_stop,
    prepare_br_frame,
    should_exit,
    signal_at,
)


def _make_bars(closes: list[float]) -> pd.DataFrame:
    n = len(closes)
    base = pd.Timestamp("2024-01-01", tz="UTC")
    return pd.DataFrame(
        {
            "open_time": [base + pd.Timedelta(hours=4 * i) for i in range(n)],
            "open": closes,
            "high": [c + 0.5 for c in closes],
            "low": [c - 0.5 for c in closes],
            "close": closes,
            "volume": [1.0] * n,
        }
    )


def test_bb_columns_no_lookahead() -> None:
    closes = [100 + np.sin(i / 5) * 5 for i in range(60)]
    bars = _make_bars(closes)
    cfg = BollingerReversionConfig(bb_window=20, bb_std_mult=2.0)
    frame = prepare_br_frame(bars, cfg)
    # SMA(20) lagged: at row T it should equal mean of closes[T-20..T-1]
    for t in range(20, 60):
        expected_sma = float(np.mean(closes[t - 20 : t]))
        actual = frame.loc[t, "sma_lagged"]
        assert abs(actual - expected_sma) < 1e-9, f"sma_lagged at {t}: {actual} vs {expected_sma}"


def test_signal_long_entry_when_close_crosses_back_above_lower_band() -> None:
    cfg = BollingerReversionConfig()
    current = pd.Series({"bb_lower_lagged": 95.0, "bb_upper_lagged": 105.0, "close": 96.0})
    previous = pd.Series({"close": 94.0})
    assert signal_at(current, previous, cfg) == 1


def test_signal_no_entry_when_no_cross() -> None:
    cfg = BollingerReversionConfig()
    current = pd.Series({"bb_lower_lagged": 95.0, "bb_upper_lagged": 105.0, "close": 100.0})
    previous = pd.Series({"close": 100.0})
    assert signal_at(current, previous, cfg) == 0


def test_signal_short_entry_when_close_crosses_back_below_upper_band() -> None:
    cfg = BollingerReversionConfig()
    current = pd.Series({"bb_lower_lagged": 95.0, "bb_upper_lagged": 105.0, "close": 104.0})
    previous = pd.Series({"close": 106.0})
    assert signal_at(current, previous, cfg) == -1


def test_signal_blocked_when_lagged_band_is_nan() -> None:
    cfg = BollingerReversionConfig()
    current = pd.Series({"bb_lower_lagged": float("nan"), "bb_upper_lagged": float("nan"), "close": 100.0})
    previous = pd.Series({"close": 90.0})
    assert signal_at(current, previous, cfg) == 0


def test_should_exit_long_when_price_reaches_middle_band() -> None:
    current = pd.Series({"sma_lagged": 100.0, "close": 100.5})
    assert should_exit(current, side=1) is True
    current2 = pd.Series({"sma_lagged": 100.0, "close": 99.5})
    assert should_exit(current2, side=1) is False


def test_should_exit_short_mirrors_long() -> None:
    current = pd.Series({"sma_lagged": 100.0, "close": 99.5})
    assert should_exit(current, side=-1) is True
    current2 = pd.Series({"sma_lagged": 100.0, "close": 100.5})
    assert should_exit(current2, side=-1) is False


def test_initial_stop_long_uses_atr_below_entry() -> None:
    cfg = BollingerReversionConfig(atr_stop_mult=2.0)
    stop = initial_stop(entry_price=100.0, side=1, atr_value=1.5, config=cfg)
    assert stop == pytest.approx(100.0 - 3.0)


def test_initial_stop_short_uses_atr_above_entry() -> None:
    cfg = BollingerReversionConfig(atr_stop_mult=2.0)
    stop = initial_stop(entry_price=100.0, side=-1, atr_value=1.5, config=cfg)
    assert stop == pytest.approx(100.0 + 3.0)


def test_initial_stop_returns_none_for_invalid_atr() -> None:
    cfg = BollingerReversionConfig()
    assert initial_stop(100.0, 1, None, cfg) is None
    assert initial_stop(100.0, 1, float("nan"), cfg) is None
    assert initial_stop(100.0, 1, 0.0, cfg) is None
