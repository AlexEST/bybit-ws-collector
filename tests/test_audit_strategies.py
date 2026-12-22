from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.backtest.engine import BacktestConfig, run_backtest
from src.research.audit_strategies import DonchianSpec, simulate_donchian, slow_ensemble_sleeve, tsmom_sleeve


def _trending_bars(seed: int, periods: int = 3000) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    drift = np.repeat(rng.normal(0.0, 0.003, periods // 100), 100)
    close = 100.0 * np.exp(np.cumsum(drift + rng.normal(0.0, 0.01, periods)))
    open_ = np.concatenate([[100.0], close[:-1]]) * (1 + rng.normal(0.0, 0.001, periods))
    index = pd.date_range("2022-01-01", periods=periods, freq="4h", tz="UTC", name="open_time")
    funding = np.where(index.hour % 8 == 0, 0.0001, 0.0)
    return pd.DataFrame(
        {
            "open": open_,
            "high": np.maximum(open_, close) * (1 + rng.uniform(0, 0.005, periods)),
            "low": np.minimum(open_, close) * (1 - rng.uniform(0, 0.005, periods)),
            "close": close,
            "funding_rate": funding,
        },
        index=index,
    )


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_engine_agrees_with_independent_implementation(seed: int) -> None:
    bars = _trending_bars(seed)
    engine_bars = bars.reset_index().assign(volume=1.0, close_time=lambda frame: frame["open_time"] + pd.Timedelta(hours=4))
    settled = bars[bars["funding_rate"] != 0]
    funding = pd.DataFrame({"funding_time": settled.index, "funding_rate": settled["funding_rate"].to_numpy(), "mark_price": np.nan})
    config = BacktestConfig.from_dict(
        {
            "symbol": "TEST",
            "market": "synthetic",
            "timeframe": "4h",
            "data": {"klines_path": "", "funding_path": ""},
            "execution": {"initial_cash": 1.0, "fee_rate": 0.0005, "slippage_bps": 10.0, "tick_size": 0.0, "step_size": 0.0},
        }
    )

    engine = run_backtest(engine_bars, funding, config)
    equity, trades = simulate_donchian(bars, DonchianSpec(), slippage=0.001)

    engine_exits = engine.trades[engine.trades["exit_reason"] == "atr_stop"]
    assert len(trades) > 10
    assert [bars.index[trade.entry_index] for trade in trades] == list(engine_exits["entry_time"])
    assert [bars.index[trade.exit_index] for trade in trades] == list(engine_exits["exit_time"])
    np.testing.assert_allclose(equity.iloc[:-1], engine.equity_curve["equity"].iloc[:-1], rtol=1e-6)


@pytest.mark.parametrize("sleeve", [slow_ensemble_sleeve, tsmom_sleeve])
def test_candidate_returns_do_not_change_when_the_future_changes(sleeve) -> None:
    bars = _trending_bars(seed=5)
    cut = 6 * 400
    altered = bars.copy()
    altered.iloc[cut:, :4] *= 2.0

    original_past = sleeve(bars, 0.001).loc[: bars.index[cut - 1]]
    altered_past = sleeve(altered, 0.001).loc[: bars.index[cut - 1]]

    assert original_past.abs().sum() > 0
    pd.testing.assert_series_equal(original_past, altered_past)
