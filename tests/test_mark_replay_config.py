from __future__ import annotations

from copy import deepcopy

from src.backtest.run_backtest import run_backtest_from_frames
from tests.helpers_synthetic import make_payload, make_synthetic_bars


def test_default_price_source_keeps_legacy_behavior() -> None:
    bars, funding = make_synthetic_bars()
    base_payload = make_payload(fee_rate=0.0004, slippage_bps=2.0, funding_multiplier=1.0)
    explicit_payload = deepcopy(base_payload)
    explicit_payload["execution"] = dict(explicit_payload["execution"])
    explicit_payload["execution"].update(
        {
            "price_source_for_signals": "last",
            "price_source_for_stops": "last",
            "price_source_for_liquidation": "last",
            "price_source_for_entries": "last",
            "price_source_for_exits": "last",
            "stop_extra_slippage_bps": 0.0,
        }
    )

    _, legacy = run_backtest_from_frames(base_payload, bars, funding)
    _, explicit = run_backtest_from_frames(explicit_payload, bars, funding)

    assert legacy.metrics["total_return"] == explicit.metrics["total_return"]
    assert legacy.metrics["sharpe"] == explicit.metrics["sharpe"]
    assert legacy.trades["entry_time"].tolist() == explicit.trades["entry_time"].tolist()
    assert legacy.trades["exit_time"].tolist() == explicit.trades["exit_time"].tolist()
