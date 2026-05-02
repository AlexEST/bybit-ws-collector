from __future__ import annotations

from src.backtest.run_backtest import run_backtest_from_frames
from tests.helpers_synthetic import make_payload, make_synthetic_bars


def test_funding_multiplier_zero_disables_funding_pnl() -> None:
    bars, funding = make_synthetic_bars()
    _, result = run_backtest_from_frames(make_payload(fee_rate=0.0004, slippage_bps=2.0, funding_multiplier=0.0), bars, funding)

    assert result.metrics["funding_total"] == 0.0
    assert float(result.trades["funding_pnl"].sum()) == 0.0


def test_funding_multiplier_two_doubles_funding_pnl() -> None:
    bars, funding = make_synthetic_bars()
    _, base = run_backtest_from_frames(make_payload(fee_rate=0.0004, slippage_bps=2.0, funding_multiplier=1.0), bars, funding)
    _, doubled = run_backtest_from_frames(make_payload(fee_rate=0.0004, slippage_bps=2.0, funding_multiplier=2.0), bars, funding)

    assert doubled.metrics["trades"] == base.metrics["trades"]
    assert doubled.metrics["funding_total"] == base.metrics["funding_total"] * 2.0
    assert doubled.trades["entry_time"].tolist() == base.trades["entry_time"].tolist()
    assert doubled.trades["exit_time"].tolist() == base.trades["exit_time"].tolist()
