from __future__ import annotations

import pandas as pd

from src.data.fetch_bybit_funding import funding_rows_to_frame
from src.data.fetch_bybit_klines import bybit_kline_rows_to_frame
from src.data.fetch_bybit_mark_klines import bybit_mark_rows_to_frame


def test_bybit_kline_rows_to_frame_parses_and_sorts() -> None:
    # Bybit returns rows in reverse startTime order.
    rows = [
        ["1704067200000", "100", "105", "99", "104", "10", "1040"],
        ["1704052800000", "95", "101", "94", "100", "12", "1170"],
    ]
    frame = bybit_kline_rows_to_frame(rows, symbol="BTCUSDT", timeframe="4h")

    assert len(frame) == 2
    assert frame["open_time"].is_monotonic_increasing
    assert frame.iloc[0]["open"] == 95.0
    assert frame.iloc[1]["close"] == 104.0
    assert "quote_asset_volume" in frame.columns


def test_bybit_mark_rows_to_frame_parses_schema() -> None:
    rows = [
        ["1704067200000", "100", "103", "98", "101"],
        ["1704052800000", "99", "102", "97", "100"],
    ]
    frame = bybit_mark_rows_to_frame(rows, symbol="BTCUSDT", timeframe="4h")

    assert len(frame) == 2
    assert frame["open_time"].is_monotonic_increasing
    assert set(["symbol", "timeframe", "source", "open_time", "open", "high", "low", "close", "close_time"]).issubset(
        frame.columns
    )
    assert frame.iloc[0]["source"] == "mark"


def test_bybit_funding_rows_to_frame_parses_schema() -> None:
    rows = [
        {"symbol": "BTCUSDT", "fundingRate": "0.0001", "fundingRateTimestamp": "1704067200000"},
        {"symbol": "BTCUSDT", "fundingRate": "-0.0002", "fundingRateTimestamp": "1704096000000"},
    ]
    frame = funding_rows_to_frame(rows)

    assert len(frame) == 2
    assert frame["funding_time"].is_monotonic_increasing
    assert frame["funding_rate"].dtype.kind in {"f", "i"}
    assert frame["mark_price"].isna().all()
