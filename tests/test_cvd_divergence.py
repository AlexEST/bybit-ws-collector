from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.research_intraday.cvd_divergence import (
    base_rate_summary,
    compute_cvd,
    compute_minute_bars,
    detect_swings_zigzag,
    divergence_at,
    evaluate_random_baseline,
    evaluate_swing_divergences,
)


def _make_trades(rows: list[tuple[int, str, float, float]]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "trade_id": f"t{idx}",
                "ts_ms": ts_ms,
                "ts_utc": pd.Timestamp(ts_ms, unit="ms", tz="UTC"),
                "symbol": "BTCUSDT",
                "taker_side": side,
                "price": price,
                "qty": qty,
                "tick_direction": "PlusTick",
                "is_block_trade": False,
            }
            for idx, (ts_ms, side, price, qty) in enumerate(rows)
        ]
    )


def test_compute_minute_bars_aggregates_buy_and_sell_qty() -> None:
    base = int(pd.Timestamp("2026-05-02 12:00:00+00:00").timestamp() * 1000)
    trades = _make_trades(
        [
            (base + 1_000, "Buy", 100.0, 0.5),
            (base + 2_000, "Buy", 101.0, 0.3),
            (base + 3_000, "Sell", 99.0, 0.2),
            (base + 60_000, "Sell", 99.0, 0.1),
        ]
    )
    bars = compute_minute_bars(trades)
    assert len(bars) == 2
    first = bars.iloc[0]
    assert first["open"] == 100.0
    assert first["close"] == 99.0
    assert first["buy_qty"] == pytest.approx(0.8)
    assert first["sell_qty"] == pytest.approx(0.2)
    assert first["delta"] == pytest.approx(0.6)


def test_compute_cvd_resets_at_utc_midnight() -> None:
    base = int(pd.Timestamp("2026-05-02 23:58:00+00:00").timestamp() * 1000)
    rows = []
    for offset_min in range(5):
        rows.append((base + offset_min * 60_000, "Buy", 100.0, 1.0))
    trades = _make_trades(rows)
    bars = compute_minute_bars(trades)
    bars_cvd = compute_cvd(bars, reset_daily=True)
    midnight_idx = bars_cvd[bars_cvd["minute_utc"] == pd.Timestamp("2026-05-03 00:00:00", tz="UTC")].index
    assert len(midnight_idx) == 1
    cvd_at_midnight = bars_cvd.loc[midnight_idx[0], "cvd"]
    assert cvd_at_midnight == 1.0
    last_pre_midnight = bars_cvd[bars_cvd["minute_utc"] < pd.Timestamp("2026-05-03 00:00:00", tz="UTC")].iloc[-1]
    assert last_pre_midnight["cvd"] == 2.0


def test_zigzag_detects_clear_swing_high_and_low() -> None:
    prices = pd.Series(
        [100.0]
        + [100 + i * 0.05 for i in range(1, 41)]
        + [102 - i * 0.07 for i in range(1, 41)]
        + [99.2 + i * 0.05 for i in range(1, 41)]
    )
    swings = detect_swings_zigzag(prices, min_reversal_pct=1.5)
    assert not swings.empty
    types = swings["swing_type"].tolist()
    assert "high" in types
    assert "low" in types


def test_zigzag_no_swings_when_movement_below_threshold() -> None:
    prices = pd.Series([100.0 + 0.1 * np.sin(i / 10) for i in range(200)])
    swings = detect_swings_zigzag(prices, min_reversal_pct=1.5)
    assert swings.empty


def test_divergence_at_swing_high_when_price_up_cvd_flat() -> None:
    minute_bars = pd.DataFrame(
        {
            "minute_utc": pd.date_range("2026-05-02 12:00:00+00:00", periods=70, freq="1min"),
            "open": [100.0 + i * 0.1 for i in range(70)],
            "close": [100.0 + i * 0.1 for i in range(70)],
            "buy_qty": [1.0] * 70,
            "sell_qty": [1.0] * 70,
            "delta": [0.0] * 70,
            "total_qty": [2.0] * 70,
            "cvd": [0.0] * 70,
        }
    )
    window = divergence_at(minute_bars, end_idx=65, swing_type="high", lookback_bars=60)
    assert window.price_slope > 0
    assert window.cvd_slope == 0.0
    assert window.divergence is True


def test_divergence_at_swing_high_negative_when_cvd_follows_price() -> None:
    minute_bars = pd.DataFrame(
        {
            "minute_utc": pd.date_range("2026-05-02 12:00:00+00:00", periods=70, freq="1min"),
            "open": [100.0 + i * 0.1 for i in range(70)],
            "close": [100.0 + i * 0.1 for i in range(70)],
            "buy_qty": [2.0 + i * 0.05 for i in range(70)],
            "sell_qty": [1.0] * 70,
            "delta": [1.0 + i * 0.05 for i in range(70)],
            "total_qty": [3.0] * 70,
            "cvd": np.cumsum([1.0 + i * 0.05 for i in range(70)]),
        }
    )
    window = divergence_at(minute_bars, end_idx=65, swing_type="high", lookback_bars=60)
    assert window.price_slope > 0
    assert window.cvd_slope > 0
    assert window.divergence is False


def test_divergence_at_swing_low_when_price_down_cvd_flat() -> None:
    minute_bars = pd.DataFrame(
        {
            "minute_utc": pd.date_range("2026-05-02 12:00:00+00:00", periods=70, freq="1min"),
            "open": [100.0 - i * 0.1 for i in range(70)],
            "close": [100.0 - i * 0.1 for i in range(70)],
            "buy_qty": [1.0] * 70,
            "sell_qty": [1.0] * 70,
            "delta": [0.0] * 70,
            "total_qty": [2.0] * 70,
            "cvd": [0.0] * 70,
        }
    )
    window = divergence_at(minute_bars, end_idx=65, swing_type="low", lookback_bars=60)
    assert window.price_slope < 0
    assert window.cvd_slope == 0.0
    assert window.divergence is True


def test_evaluate_swing_divergences_handles_empty_swings() -> None:
    minute_bars = pd.DataFrame(
        {"minute_utc": pd.date_range("2026-05-02", periods=10, freq="1min"), "close": [100.0] * 10, "cvd": [0.0] * 10}
    )
    out = evaluate_swing_divergences(minute_bars, pd.DataFrame(), lookback_bars=60)
    assert out.empty


def test_random_baseline_excludes_neighborhood_of_swings() -> None:
    minute_bars = pd.DataFrame(
        {
            "minute_utc": pd.date_range("2026-05-02", periods=500, freq="1min"),
            "close": [100.0 + i * 0.01 for i in range(500)],
            "cvd": [0.0] * 500,
        }
    )
    swing_indices = [100, 250, 400]
    baseline = evaluate_random_baseline(
        minute_bars,
        swing_indices=swing_indices,
        n_samples=50,
        lookback_bars=60,
        seed=1,
        exclusion_radius_bars=30,
    )
    chosen_indices = [
        minute_bars.index[minute_bars["minute_utc"] == ts][0] for ts in baseline["minute_utc"]
    ]
    for idx in chosen_indices:
        for swing_idx in swing_indices:
            assert abs(idx - swing_idx) > 30


def test_base_rate_summary_computes_lift() -> None:
    swing_div = pd.DataFrame({"divergence": [True, True, False, True]})
    random_div = pd.DataFrame({"any_divergence": [True, False, False, False, False]})
    summary = base_rate_summary(swing_div, random_div)
    assert summary["n_swings"] == 4
    assert summary["n_swing_divergences"] == 3
    assert summary["swing_divergence_rate"] == 0.75
    assert summary["random_divergence_rate"] == 0.2
    assert summary["lift"] == 0.55
