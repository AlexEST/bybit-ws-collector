from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.features.indicators import atr, donchian_channel, regime_filter


@dataclass(frozen=True)
class DonchianTrendConfig:
    regime_timeframe: str = "1d"
    regime_ma_window: int = 200
    donchian_window: int = 55
    atr_window: int = 20
    atr_multiplier: float = 3.0
    direction: str = "both"


def prepare_strategy_frame(
    bars: pd.DataFrame,
    base_timeframe: str,
    config: DonchianTrendConfig,
) -> pd.DataFrame:
    frame = bars.copy().sort_values("open_time").reset_index(drop=True)
    frame["previous_close"] = frame["close"].shift(1)
    frame["atr"] = atr(frame["high"], frame["low"], frame["close"], config.atr_window)
    frame["atr_lagged"] = frame["atr"].shift(1)
    frame["atr_lagged_pct"] = frame["atr_lagged"] / frame["previous_close"]
    upper, lower = donchian_channel(frame["high"], frame["low"], config.donchian_window)
    frame["donchian_upper"] = upper
    frame["donchian_lower"] = lower

    regime = regime_filter(
        bars=frame,
        base_timeframe=base_timeframe,
        regime_timeframe=config.regime_timeframe,
        ma_window=config.regime_ma_window,
    )
    frame = pd.merge_asof(
        frame.sort_values("open_time"),
        regime.sort_values("effective_time"),
        left_on="open_time",
        right_on="effective_time",
        direction="backward",
    )
    frame["regime_state"] = frame["regime_state"].fillna(0).astype(int)
    frame["regime_ma"] = frame["regime_ma"].astype(float)
    frame["signal_long_ready"] = (frame["regime_state"] > 0) & frame["donchian_upper"].notna()
    frame["signal_short_ready"] = (frame["regime_state"] < 0) & frame["donchian_lower"].notna()
    return frame
