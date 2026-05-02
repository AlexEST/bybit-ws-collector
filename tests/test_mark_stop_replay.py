from __future__ import annotations

from copy import deepcopy

import pandas as pd

from src.backtest.run_backtest import run_backtest_from_frames
from tests.helpers_synthetic import make_payload, make_synthetic_bars


def _mark_from_last(
    bars: pd.DataFrame,
    *,
    low_shift_after_index: int = -1,
    low_shift_value: float = 0.0,
    uniform_price_shift: float = 0.0,
) -> pd.DataFrame:
    mark = bars[["open_time", "open", "high", "low", "close", "close_time"]].copy()
    for column in ("open", "high", "low", "close"):
        mark[column] = mark[column] + uniform_price_shift
    if low_shift_after_index >= 0:
        mask = mark.index >= low_shift_after_index
        mark.loc[mask, "low"] = mark.loc[mask, "low"] - low_shift_value
    mark["symbol"] = "BTCUSDT"
    mark["timeframe"] = "4h"
    mark["source"] = "mark"
    return mark


def _base_payload() -> dict[str, object]:
    payload = make_payload(fee_rate=0.0004, slippage_bps=2.0, funding_multiplier=1.0)
    payload["execution"].update(
        {
            "price_source_for_signals": "last",
            "price_source_for_stops": "last",
            "price_source_for_liquidation": "last",
            "price_source_for_entries": "last",
            "price_source_for_exits": "last",
            "stop_extra_slippage_bps": 0.0,
        }
    )
    return payload


def test_mark_stop_replay_uses_mark_high_low_for_stop_trigger() -> None:
    bars, funding = make_synthetic_bars()
    mark = _mark_from_last(bars, low_shift_after_index=32, low_shift_value=20.0)

    last_payload = _base_payload()
    mark_payload = deepcopy(last_payload)
    mark_payload["execution"]["price_source_for_stops"] = "mark"
    mark_payload["execution"]["price_source_for_liquidation"] = "mark"

    _, last_result = run_backtest_from_frames(last_payload, bars, funding, mark_bars=mark)
    _, mark_result = run_backtest_from_frames(mark_payload, bars, funding, mark_bars=mark)

    last_stop_exits = int(last_result.trades["exit_reason"].eq("atr_stop").sum())
    mark_stop_exits = int(mark_result.trades["exit_reason"].eq("atr_stop").sum())

    assert mark_stop_exits >= last_stop_exits
    assert mark_result.metrics["total_return"] <= last_result.metrics["total_return"]


def test_entry_exit_fills_follow_configured_price_source() -> None:
    bars, funding = make_synthetic_bars()
    mark = _mark_from_last(bars, uniform_price_shift=10.0)

    last_fill_payload = _base_payload()
    mark_fill_payload = deepcopy(last_fill_payload)
    mark_fill_payload["execution"]["price_source_for_entries"] = "mark"
    mark_fill_payload["execution"]["price_source_for_exits"] = "mark"

    _, last_fill_result = run_backtest_from_frames(last_fill_payload, bars, funding, mark_bars=mark)
    _, mark_fill_result = run_backtest_from_frames(mark_fill_payload, bars, funding, mark_bars=mark)

    assert not last_fill_result.trades.empty
    assert not mark_fill_result.trades.empty
    assert mark_fill_result.trades["entry_price"].iloc[0] > last_fill_result.trades["entry_price"].iloc[0]
