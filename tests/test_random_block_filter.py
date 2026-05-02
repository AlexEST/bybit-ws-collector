from __future__ import annotations

import pandas as pd
import pytest

from src.backtest.engine import run_backtest
from src.backtest.run_backtest import run_backtest_from_frames
from tests.helpers_synthetic import make_payload, make_synthetic_bars


def _payload_with_random_block(probability: float, seed: int) -> dict[str, object]:
    payload = make_payload(fee_rate=0.0004, slippage_bps=2.0)
    payload["risk"] = {
        "random_entry_block_probability": probability,
        "random_entry_block_seed": seed,
    }
    return payload


def test_random_block_is_deterministic_for_same_seed() -> None:
    bars, funding = make_synthetic_bars()
    payload_a = _payload_with_random_block(0.50, seed=123)
    payload_b = _payload_with_random_block(0.50, seed=123)
    _, result_a = run_backtest_from_frames(payload_a, bars, funding)
    _, result_b = run_backtest_from_frames(payload_b, bars, funding)
    assert len(result_a.trades) == len(result_b.trades)
    if not result_a.trades.empty:
        pd.testing.assert_frame_equal(
            result_a.trades.reset_index(drop=True),
            result_b.trades.reset_index(drop=True),
            check_dtype=False,
        )


def test_random_block_differs_across_seeds() -> None:
    bars, funding = make_synthetic_bars()
    payload_a = _payload_with_random_block(0.50, seed=1)
    payload_b = _payload_with_random_block(0.50, seed=999)
    _, result_a = run_backtest_from_frames(payload_a, bars, funding)
    _, result_b = run_backtest_from_frames(payload_b, bars, funding)
    block_a = result_a.signals[result_a.signals["risk_block_reason"].str.contains("random_block", na=False)]
    block_b = result_b.signals[result_b.signals["risk_block_reason"].str.contains("random_block", na=False)]
    assert not block_a["open_time"].equals(block_b["open_time"]) or block_a.empty


def test_random_block_disabled_by_default() -> None:
    bars, funding = make_synthetic_bars()
    payload = make_payload(fee_rate=0.0004, slippage_bps=2.0)
    _, result = run_backtest_from_frames(payload, bars, funding)
    block_rows = result.signals[result.signals["risk_block_reason"].str.contains("random_block", na=False)]
    assert block_rows.empty
