from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data.bybit.ws_trade_stream import (
    StreamState,
    TRADE_COLUMNS,
    _flush_buffer,
    _parse_trade_row,
    _utc_day_key,
    _write_heartbeat,
)


def test_parse_trade_row_maps_bybit_v5_fields() -> None:
    item = {
        "T": 1714000000000,
        "s": "BTCUSDT",
        "S": "Buy",
        "v": "0.123",
        "p": "65000.50",
        "L": "PlusTick",
        "i": "abc-1",
        "BT": False,
    }
    row = _parse_trade_row(item)
    assert row["trade_id"] == "abc-1"
    assert row["ts_ms"] == 1714000000000
    assert row["symbol"] == "BTCUSDT"
    assert row["taker_side"] == "Buy"
    assert row["price"] == 65000.50
    assert row["qty"] == 0.123
    assert row["tick_direction"] == "PlusTick"
    assert row["is_block_trade"] is False
    assert isinstance(row["ts_utc"], pd.Timestamp)
    assert row["ts_utc"].tz is not None


def test_utc_day_key_uses_utc_floor() -> None:
    ts_ms = int(pd.Timestamp("2024-06-15 23:59:00+00:00").timestamp() * 1000)
    assert _utc_day_key(ts_ms) == "2024-06-15"
    next_day_ms = int(pd.Timestamp("2024-06-16 00:00:01+00:00").timestamp() * 1000)
    assert _utc_day_key(next_day_ms) == "2024-06-16"


def test_flush_buffer_writes_per_day_parquet_with_dedup(tmp_path: Path) -> None:
    state = StreamState()
    base_ms = int(pd.Timestamp("2024-06-15 12:00:00+00:00").timestamp() * 1000)
    state.trade_buffer = [
        _parse_trade_row({"T": base_ms, "s": "BTCUSDT", "S": "Buy", "v": "0.1", "p": "100", "i": "t1", "L": "PlusTick"}),
        _parse_trade_row({"T": base_ms + 1000, "s": "BTCUSDT", "S": "Sell", "v": "0.2", "p": "99", "i": "t2", "L": "MinusTick"}),
        _parse_trade_row({"T": base_ms + 86_400_000, "s": "BTCUSDT", "S": "Buy", "v": "0.3", "p": "105", "i": "t3", "L": "PlusTick"}),
    ]
    state.last_trade_ts_ms = base_ms + 86_400_000
    written = _flush_buffer(tmp_path, state)
    assert set(written.keys()) == {"2024-06-15", "2024-06-16"}
    day1 = pd.read_parquet(tmp_path / "2024-06-15.parquet")
    day2 = pd.read_parquet(tmp_path / "2024-06-16.parquet")
    assert len(day1) == 2
    assert len(day2) == 1
    assert list(day1.columns) == TRADE_COLUMNS
    assert state.trade_buffer == []
    assert "2024-06-15" in state.flushed_days

    state.trade_buffer = [
        _parse_trade_row({"T": base_ms, "s": "BTCUSDT", "S": "Buy", "v": "0.1", "p": "100", "i": "t1", "L": "PlusTick"}),
        _parse_trade_row({"T": base_ms + 2000, "s": "BTCUSDT", "S": "Sell", "v": "0.5", "p": "98", "i": "t4", "L": "MinusTick"}),
    ]
    _flush_buffer(tmp_path, state)
    day1_after = pd.read_parquet(tmp_path / "2024-06-15.parquet")
    assert len(day1_after) == 3
    assert set(day1_after["trade_id"]) == {"t1", "t2", "t4"}


def test_write_heartbeat_appends_with_header_only_once(tmp_path: Path) -> None:
    _write_heartbeat(tmp_path, event_type="connected", last_trade_ts_ms=None, message="hello")
    _write_heartbeat(tmp_path, event_type="heartbeat", last_trade_ts_ms=1714000000000, message="ok")
    csv_path = tmp_path / "_heartbeats.csv"
    text = csv_path.read_text(encoding="utf-8")
    assert text.count("event_type") == 1
    lines = [line for line in text.strip().splitlines() if line]
    assert len(lines) == 3
