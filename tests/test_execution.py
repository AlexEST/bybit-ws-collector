from __future__ import annotations

from src.backtest.execution import stop_entry_fill_price, stop_exit_fill_price


def test_buy_stop_entry_fills_at_gap_open_when_market_opens_above_stop() -> None:
    fill = stop_entry_fill_price(
        side="buy",
        stop_price=100.0,
        bar_open=101.0,
        bar_high=105.0,
        bar_low=99.0,
        tick_size=0.1,
        slippage_bps=10.0,
    )

    assert fill == 101.2


def test_long_stop_exit_uses_gap_open_when_price_opens_below_stop() -> None:
    fill = stop_exit_fill_price(
        position_side="long",
        stop_price=95.0,
        bar_open=94.0,
        bar_high=96.0,
        bar_low=90.0,
        tick_size=0.1,
        slippage_bps=10.0,
    )

    assert fill == 93.9
