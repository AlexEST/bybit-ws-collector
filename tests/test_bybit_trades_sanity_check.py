from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research_intraday.bybit_trades_sanity_check import (
    compute_taker_delta,
    evaluate_agreement,
    load_day_trades,
    load_daily_candle,
    run_sanity_check,
    write_summary_markdown,
)


def _make_trades(rows: list[tuple[int, str, float, float]], path: Path) -> Path:
    frame = pd.DataFrame(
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
    frame.to_parquet(path, index=False)
    return path


def test_compute_taker_delta_groups_by_side(tmp_path: Path) -> None:
    base_ms = int(pd.Timestamp("2024-06-15 12:00:00+00:00").timestamp() * 1000)
    path = _make_trades(
        [
            (base_ms, "Buy", 100.0, 0.5),
            (base_ms + 1000, "Buy", 101.0, 0.3),
            (base_ms + 2000, "Sell", 99.0, 0.2),
        ],
        tmp_path / "2024-06-15.parquet",
    )
    trades = load_day_trades(path)
    delta = compute_taker_delta(trades)
    assert delta["buy_qty"] == 0.8
    assert delta["sell_qty"] == 0.2
    assert delta["net_taker_delta"] == pytest_approx(0.6)
    assert delta["buy_count"] == 2
    assert delta["sell_count"] == 1
    assert delta["total_volume"] == pytest_approx(1.0)


def test_evaluate_agreement_signs() -> None:
    assert evaluate_agreement(1.0, 1.0)["agreement"] == "agree"
    assert evaluate_agreement(-1.0, -1.0)["agreement"] == "agree"
    assert evaluate_agreement(1.0, -1.0)["agreement"] == "disagree"
    assert evaluate_agreement(-1.0, 1.0)["agreement"] == "disagree"
    assert evaluate_agreement(0.0, 1.0)["agreement"] == "zero"
    assert evaluate_agreement(1.0, 0.0)["agreement"] == "zero"


def test_run_sanity_check_agreement_when_buys_dominate_on_up_day(tmp_path: Path) -> None:
    base_ms = int(pd.Timestamp("2024-06-15 12:00:00+00:00").timestamp() * 1000)
    trades_path = _make_trades(
        [
            (base_ms, "Buy", 100.0, 1.0),
            (base_ms + 1000, "Buy", 101.0, 1.0),
            (base_ms + 2000, "Sell", 100.5, 0.5),
        ],
        tmp_path / "2024-06-15.parquet",
    )
    klines_path = tmp_path / "candles.csv"
    klines_path.write_text(
        "timestamp,open,high,low,close,volume\n2024-06-15 00:00:00+00:00,100.0,102.0,99.0,101.5,1000.0\n",
        encoding="utf-8",
    )
    result = run_sanity_check(trades_path=trades_path, daily_klines_path=klines_path, day="2024-06-15")
    assert result["agreement"] == "agree"
    assert result["net_taker_delta"] == pytest_approx(1.5)
    assert result["price_change"] == pytest_approx(1.5)


def test_run_sanity_check_disagreement_when_buys_dominate_on_down_day(tmp_path: Path) -> None:
    base_ms = int(pd.Timestamp("2024-06-15 12:00:00+00:00").timestamp() * 1000)
    trades_path = _make_trades(
        [
            (base_ms, "Buy", 100.0, 1.0),
            (base_ms + 1000, "Buy", 99.0, 1.0),
            (base_ms + 2000, "Sell", 99.0, 0.1),
        ],
        tmp_path / "2024-06-15.parquet",
    )
    klines_path = tmp_path / "candles.csv"
    klines_path.write_text(
        "timestamp,open,high,low,close,volume\n2024-06-15 00:00:00+00:00,100.0,102.0,95.0,96.0,1000.0\n",
        encoding="utf-8",
    )
    result = run_sanity_check(trades_path=trades_path, daily_klines_path=klines_path, day="2024-06-15")
    assert result["agreement"] == "disagree"


def test_write_summary_markdown_renders_all_fields(tmp_path: Path) -> None:
    result = {
        "day": "2024-06-15",
        "trades_path": "x.parquet",
        "buy_count": 10,
        "buy_qty": 1.5,
        "sell_count": 5,
        "sell_qty": 0.5,
        "net_taker_delta": 1.0,
        "total_volume": 2.0,
        "first_trade_ts": "2024-06-15T00:00:00+00:00",
        "last_trade_ts": "2024-06-15T23:59:59+00:00",
        "candle_available": True,
        "candle_open": 100.0,
        "candle_close": 102.0,
        "price_change": 2.0,
        "price_change_pct": 0.02,
        "agreement": "agree",
        "agreement_score": 1,
    }
    out = tmp_path / "summary.md"
    write_summary_markdown(result, out)
    text = out.read_text(encoding="utf-8")
    assert "agreement" in text
    assert "Net taker delta" in text


def test_load_daily_candle_returns_none_when_day_missing(tmp_path: Path) -> None:
    klines_path = tmp_path / "candles.csv"
    klines_path.write_text(
        "timestamp,open,high,low,close,volume\n2024-06-15 00:00:00+00:00,100,101,99,100.5,1\n",
        encoding="utf-8",
    )
    assert load_daily_candle(klines_path, "2024-06-16") is None


def test_load_daily_candle_supports_open_time_column_name(tmp_path: Path) -> None:
    klines_path = tmp_path / "candles.csv"
    klines_path.write_text(
        "open_time,open,high,low,close,volume\n2024-06-15 00:00:00+00:00,100,101,99,100.5,1\n",
        encoding="utf-8",
    )
    candle = load_daily_candle(klines_path, "2024-06-15")
    assert candle is not None
    assert candle["close"] == 100.5


def pytest_approx(value: float, tol: float = 1e-9) -> float:
    import pytest as _pytest

    return _pytest.approx(value, abs=tol)
