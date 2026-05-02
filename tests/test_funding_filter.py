from __future__ import annotations

import pandas as pd
import pytest

from src.backtest.engine import _compute_funding_percentile_table, _merge_latest_funding_rate
from src.backtest.risk import RiskConfig, funding_percentile_blocks_side


def _make_funding(rates: list[float]) -> pd.DataFrame:
    base = pd.Timestamp("2024-01-01 00:00:00+00:00")
    return pd.DataFrame(
        {
            "funding_time": [base + pd.Timedelta(hours=8 * i) for i in range(len(rates))],
            "funding_rate": rates,
            "symbol": ["BTCUSDT"] * len(rates),
            "source": ["bybit"] * len(rates),
            "mark_price": [100.0] * len(rates),
        }
    )


def test_percentile_uses_only_strictly_prior_events() -> None:
    funding = _make_funding([0.0001] * 30 + [0.0050])
    table = _compute_funding_percentile_table(funding, lookback_events=30, min_observations=10)
    assert pd.isna(table.iloc[0]["funding_percentile"])
    assert pd.isna(table.iloc[9]["funding_percentile"])
    assert table.iloc[10]["funding_percentile"] == pytest.approx(0.0)
    extreme = table.iloc[-1]
    assert extreme["funding_percentile"] == pytest.approx(1.0)


def test_percentile_min_observations_gate() -> None:
    funding = _make_funding([0.0001, 0.0002, 0.0003, 0.0004, 0.0005])
    table = _compute_funding_percentile_table(funding, lookback_events=30, min_observations=10)
    assert table["funding_percentile"].isna().all()


def test_long_block_when_funding_percentile_above_threshold() -> None:
    risk = RiskConfig(funding_block_long_above_pct=0.90)
    blocked, reason = funding_percentile_blocks_side(side=1, percentile=0.95, risk=risk)
    assert blocked is True
    assert reason.startswith("funding_pct_long_block")
    blocked, _ = funding_percentile_blocks_side(side=1, percentile=0.85, risk=risk)
    assert blocked is False


def test_short_block_when_funding_percentile_below_threshold() -> None:
    risk = RiskConfig(funding_block_short_below_pct=0.10)
    blocked, reason = funding_percentile_blocks_side(side=-1, percentile=0.05, risk=risk)
    assert blocked is True
    assert reason.startswith("funding_pct_short_block")
    blocked, _ = funding_percentile_blocks_side(side=-1, percentile=0.20, risk=risk)
    assert blocked is False


def test_filter_no_op_when_thresholds_unset() -> None:
    risk = RiskConfig()
    blocked, _ = funding_percentile_blocks_side(side=1, percentile=0.99, risk=risk)
    assert blocked is False
    blocked, _ = funding_percentile_blocks_side(side=-1, percentile=0.01, risk=risk)
    assert blocked is False


def test_filter_no_op_when_percentile_is_none() -> None:
    risk = RiskConfig(funding_block_long_above_pct=0.90, funding_block_short_below_pct=0.10)
    blocked, _ = funding_percentile_blocks_side(side=1, percentile=None, risk=risk)
    assert blocked is False
    blocked, _ = funding_percentile_blocks_side(side=-1, percentile=None, risk=risk)
    assert blocked is False


def test_reverse_filter_blocks_long_when_percentile_low() -> None:
    risk = RiskConfig(funding_block_long_below_pct=0.10)
    blocked, reason = funding_percentile_blocks_side(side=1, percentile=0.05, risk=risk)
    assert blocked is True
    assert "reverse" in reason
    blocked, _ = funding_percentile_blocks_side(side=1, percentile=0.50, risk=risk)
    assert blocked is False


def test_reverse_filter_blocks_short_when_percentile_high() -> None:
    risk = RiskConfig(funding_block_short_above_pct=0.90)
    blocked, reason = funding_percentile_blocks_side(side=-1, percentile=0.95, risk=risk)
    assert blocked is True
    assert "reverse" in reason
    blocked, _ = funding_percentile_blocks_side(side=-1, percentile=0.50, risk=risk)
    assert blocked is False


def test_forward_and_reverse_filter_are_mutually_exclusive_by_threshold() -> None:
    risk = RiskConfig(
        funding_block_long_above_pct=0.90,
        funding_block_long_below_pct=0.10,
        funding_block_short_below_pct=0.10,
        funding_block_short_above_pct=0.90,
    )
    blocked_high_long, _ = funding_percentile_blocks_side(side=1, percentile=0.95, risk=risk)
    blocked_low_long, _ = funding_percentile_blocks_side(side=1, percentile=0.05, risk=risk)
    blocked_mid_long, _ = funding_percentile_blocks_side(side=1, percentile=0.50, risk=risk)
    assert blocked_high_long is True
    assert blocked_low_long is True
    assert blocked_mid_long is False


def test_merge_attaches_percentile_column_lookahead_safe() -> None:
    funding = _make_funding([0.0001] * 40 + [0.0080])
    base = pd.Timestamp("2024-01-01 00:00:00+00:00")
    bars = pd.DataFrame(
        {
            "open_time": [base + pd.Timedelta(hours=4 * i) for i in range(90)],
        }
    )
    merged = _merge_latest_funding_rate(
        bars,
        funding,
        percentile_lookback_events=30,
        percentile_min_observations=10,
    )
    assert "latest_funding_percentile" in merged.columns
    extreme_funding_time = funding.iloc[-1]["funding_time"]
    pre_extreme = merged[merged["open_time"] < extreme_funding_time]
    assert pre_extreme["latest_funding_percentile"].max() < 0.99
    post_extreme = merged[merged["open_time"] >= extreme_funding_time]
    assert post_extreme["latest_funding_percentile"].iloc[0] == pytest.approx(1.0)
