from __future__ import annotations

import pandas as pd

from src.backtest.run_backtest import run_backtest_from_frames
from tests.helpers_synthetic import make_payload, make_synthetic_bars


def _mark_with_missing_prefix(bars: pd.DataFrame, missing_prefix_bars: int) -> pd.DataFrame:
    mark = bars[["open_time", "open", "high", "low", "close", "close_time"]].copy()
    mark = mark.iloc[missing_prefix_bars:].reset_index(drop=True)
    mark["symbol"] = "BTCUSDT"
    mark["timeframe"] = "4h"
    mark["source"] = "mark"
    return mark


def _base_payload() -> dict[str, object]:
    payload = make_payload(fee_rate=0.0004, slippage_bps=2.0, funding_multiplier=1.0)
    payload["execution"].update(
        {
            "price_source_for_signals": "last",
            "price_source_for_stops": "mark",
            "price_source_for_liquidation": "mark",
            "price_source_for_entries": "last",
            "price_source_for_exits": "last",
        }
    )
    return payload


def test_strict_auto_and_explicit_strict_starts_can_be_compared() -> None:
    bars, funding = make_synthetic_bars()
    mark = _mark_with_missing_prefix(bars, missing_prefix_bars=3)
    strict_start = bars["open_time"].iloc[3].strftime("%Y-%m-%d %H:%M:%S%z")

    auto_payload = _base_payload()
    auto_payload["execution"]["mark_fallback_mode"] = "strict_skip_until_full_coverage"

    explicit_payload = _base_payload()
    explicit_payload["execution"]["mark_fallback_mode"] = "strict_error"
    explicit_payload["data"]["start"] = strict_start

    _, auto_result = run_backtest_from_frames(auto_payload, bars, funding, mark_bars=mark)
    _, explicit_result = run_backtest_from_frames(explicit_payload, bars, funding, mark_bars=mark)

    assert auto_result.metrics["effective_start"] == explicit_result.metrics["effective_start"]
    assert auto_result.metrics["mark_fallback_bars"] == 0.0
    assert explicit_result.metrics["mark_fallback_bars"] == 0.0
