"""Indicator warm-up: how much history a run needs before its start, and how to report only the traded window."""
from __future__ import annotations

from dataclasses import fields, replace
from typing import Any

import pandas as pd

from src.backtest.engine import BacktestResult
from src.backtest.metrics import compute_metrics
from src.config_utils import normalize_config_payload
from src.features.indicators import TIMEFRAME_TO_DELTA
from src.strategies.donchian_trend import DonchianTrendConfig


def indicator_warmup(config_payload: dict[str, Any]) -> pd.Timedelta:
    """History needed before the first tradable bar so that no indicator starts cold."""
    strategy_payload = normalize_config_payload(config_payload).get("strategy", {})
    known_fields = {item.name for item in fields(DonchianTrendConfig)}
    strategy = DonchianTrendConfig(**{key: value for key, value in strategy_payload.items() if key in known_fields})

    base_delta = TIMEFRAME_TO_DELTA[config_payload["timeframe"]]
    bars_per_regime = max(int(TIMEFRAME_TO_DELTA[strategy.regime_timeframe] / base_delta), 1)
    # One extra regime period, because the first one in the slice is usually partial.
    regime_bars = (strategy.regime_ma_window + 1) * bars_per_regime + 2
    signal_bars = max(strategy.donchian_window, strategy.atr_window) + 5
    return base_delta * max(regime_bars, signal_bars)


def trim_to_requested_start(result: BacktestResult, timeframe: str) -> BacktestResult:
    """Drop warm-up bars, so curves, signals and metrics describe only the window that could trade."""
    start = pd.Timestamp(result.metrics["requested_start"])
    if result.equity_curve["timestamp"].iloc[0] >= start:
        return result
    equity_curve = result.equity_curve[result.equity_curve["timestamp"] >= start].reset_index(drop=True)
    signals = result.signals[result.signals["open_time"] >= start].reset_index(drop=True)
    window_metrics = compute_metrics(
        equity_curve,
        result.trades,
        timeframe,
        initial_equity=result.metrics["initial_equity"],
    )
    return replace(result, equity_curve=equity_curve, signals=signals, metrics={**result.metrics, **window_metrics})
