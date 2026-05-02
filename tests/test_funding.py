from __future__ import annotations

import pandas as pd

from src.backtest.portfolio import Portfolio


def test_positive_funding_costs_long_and_pays_short() -> None:
    long_portfolio = Portfolio(initial_cash=1000.0)
    long_portfolio.enter(
        side=1,
        quantity=1.0,
        fill_price=100.0,
        fee_paid=0.0,
        timestamp=pd.Timestamp("2024-01-01", tz="UTC"),
        bar_index=0,
        initial_stop=None,
    )
    cash_flow_long = long_portfolio.apply_funding(
        timestamp=pd.Timestamp("2024-01-01 08:00:00", tz="UTC"),
        funding_rate=0.001,
        mark_price=100.0,
    )

    short_portfolio = Portfolio(initial_cash=1000.0)
    short_portfolio.enter(
        side=-1,
        quantity=1.0,
        fill_price=100.0,
        fee_paid=0.0,
        timestamp=pd.Timestamp("2024-01-01", tz="UTC"),
        bar_index=0,
        initial_stop=None,
    )
    cash_flow_short = short_portfolio.apply_funding(
        timestamp=pd.Timestamp("2024-01-01 08:00:00", tz="UTC"),
        funding_rate=0.001,
        mark_price=100.0,
    )

    assert cash_flow_long == -0.1
    assert cash_flow_short == 0.1
