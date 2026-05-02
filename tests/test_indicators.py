from __future__ import annotations

import pandas as pd

from src.features.indicators import atr, donchian_channel


def test_donchian_channel_uses_only_prior_bars() -> None:
    high = pd.Series([10, 11, 12, 13, 14], dtype=float)
    low = pd.Series([8, 8.5, 9, 10, 11], dtype=float)
    upper, lower = donchian_channel(high, low, window=3)

    assert pd.isna(upper.iloc[2])
    assert upper.iloc[3] == 12
    assert lower.iloc[3] == 8


def test_atr_returns_positive_values_after_window() -> None:
    high = pd.Series([10, 11, 12, 13, 14], dtype=float)
    low = pd.Series([9, 10, 11, 12, 13], dtype=float)
    close = pd.Series([9.5, 10.5, 11.5, 12.5, 13.5], dtype=float)
    values = atr(high, low, close, window=3)

    assert pd.isna(values.iloc[1])
    assert values.iloc[-1] > 0
