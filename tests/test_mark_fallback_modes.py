from __future__ import annotations

from copy import deepcopy

import pandas as pd
import pytest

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
            "stop_extra_slippage_bps": 0.0,
        }
    )
    return payload


def test_strict_error_raises_if_mark_bars_missing() -> None:
    bars, funding = make_synthetic_bars()
    mark = _mark_with_missing_prefix(bars, missing_prefix_bars=3)
    payload = _base_payload()
    payload["execution"]["mark_fallback_mode"] = "strict_error"

    with pytest.raises(ValueError):
        run_backtest_from_frames(payload, bars, funding, mark_bars=mark)


def test_strict_skip_until_full_coverage_adjusts_effective_start() -> None:
    bars, funding = make_synthetic_bars()
    mark = _mark_with_missing_prefix(bars, missing_prefix_bars=3)
    payload = _base_payload()
    payload["execution"]["mark_fallback_mode"] = "strict_skip_until_full_coverage"

    _, result = run_backtest_from_frames(payload, bars, funding, mark_bars=mark)

    assert result.metrics["effective_start"] == bars["open_time"].iloc[3].isoformat()
    assert result.metrics["mark_fallback_bars"] == 0.0


def test_allow_last_fallback_preserves_legacy_behavior() -> None:
    bars, funding = make_synthetic_bars()
    mark = _mark_with_missing_prefix(bars, missing_prefix_bars=3)
    payload = _base_payload()
    payload["execution"]["mark_fallback_mode"] = "allow_last_fallback"

    _, result = run_backtest_from_frames(payload, bars, funding, mark_bars=mark)

    assert result.metrics["requested_start"] == bars["open_time"].iloc[0].isoformat()
    assert result.metrics["mark_fallback_bars"] == 3.0
