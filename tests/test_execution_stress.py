from __future__ import annotations

from src.backtest.run_backtest import run_backtest_from_frames
from tests.helpers_synthetic import make_payload, make_synthetic_bars


def test_higher_fee_and_slippage_do_not_improve_execution_economics() -> None:
    bars, funding = make_synthetic_bars()
    _, low_cost = run_backtest_from_frames(make_payload(fee_rate=0.0004, slippage_bps=0.0), bars, funding)
    _, high_cost = run_backtest_from_frames(make_payload(fee_rate=0.0010, slippage_bps=20.0), bars, funding)

    assert low_cost.metrics["trades"] == high_cost.metrics["trades"]
    assert high_cost.metrics["fees_total"] >= low_cost.metrics["fees_total"]
    assert high_cost.metrics["net_pnl"] <= low_cost.metrics["net_pnl"]
    assert high_cost.metrics["final_equity"] <= low_cost.metrics["final_equity"]
