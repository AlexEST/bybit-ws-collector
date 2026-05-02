from __future__ import annotations

from copy import deepcopy

from src.backtest.run_backtest import run_backtest_from_frames
from tests.helpers_synthetic import make_payload, make_synthetic_bars


def _payload_with_extra_stop_slippage(stop_extra_slippage_bps: float) -> dict[str, object]:
    payload = make_payload(fee_rate=0.0004, slippage_bps=2.0, funding_multiplier=1.0)
    payload["execution"].update(
        {
            "price_source_for_signals": "last",
            "price_source_for_stops": "last",
            "price_source_for_liquidation": "last",
            "price_source_for_entries": "last",
            "price_source_for_exits": "last",
            "stop_extra_slippage_bps": stop_extra_slippage_bps,
        }
    )
    return payload


def test_stop_extra_slippage_only_affects_stop_exits() -> None:
    bars, funding = make_synthetic_bars()
    zero_payload = _payload_with_extra_stop_slippage(0.0)
    stressed_payload = _payload_with_extra_stop_slippage(10.0)

    _, zero = run_backtest_from_frames(zero_payload, bars, funding)
    _, stressed = run_backtest_from_frames(stressed_payload, bars, funding)

    assert zero.trades["entry_time"].tolist() == stressed.trades["entry_time"].tolist()
    assert zero.trades["exit_time"].tolist() == stressed.trades["exit_time"].tolist()
    assert zero.trades["exit_reason"].tolist() == stressed.trades["exit_reason"].tolist()

    merged = zero.trades.merge(stressed.trades, on="trade_id", suffixes=("_zero", "_stressed"))
    stop_rows = merged[merged["exit_reason_zero"] == "atr_stop"]
    non_stop_rows = merged[merged["exit_reason_zero"] != "atr_stop"]

    assert not stop_rows.empty
    for row in stop_rows.to_dict("records"):
        if row["side_zero"] == "long":
            assert row["exit_price_stressed"] <= row["exit_price_zero"]
        else:
            assert row["exit_price_stressed"] >= row["exit_price_zero"]

    if not non_stop_rows.empty:
        assert non_stop_rows["exit_price_zero"].tolist() == non_stop_rows["exit_price_stressed"].tolist()
