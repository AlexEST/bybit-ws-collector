from __future__ import annotations

from src.data.bybit.bybit_storage import normalize_bybit_funding_rows, normalize_bybit_kline_rows


def test_bybit_kline_normalization_matches_internal_schema() -> None:
    rows = [
        ["1704067200000", "100", "101", "99", "100.5", "10", "1000"],
        ["1704052800000", "98", "100", "97", "99", "12", "1200"],
    ]
    frame = normalize_bybit_kline_rows(rows, symbol="BTCUSDT", timeframe="4h", source="last")
    expected = {"open_time", "open", "high", "low", "close", "volume", "close_time", "symbol", "timeframe", "source"}
    assert expected.issubset(frame.columns)
    assert frame["open_time"].is_monotonic_increasing
    assert frame.iloc[0]["source"] == "last"


def test_bybit_funding_normalization_has_required_columns() -> None:
    rows = [
        {"symbol": "BTCUSDT", "fundingRate": "0.001", "fundingRateTimestamp": "1704067200000"},
        {"symbol": "BTCUSDT", "fundingRate": "-0.0005", "fundingRateTimestamp": "1704096000000"},
    ]
    frame = normalize_bybit_funding_rows(rows, symbol="BTCUSDT")
    expected = {"funding_time", "funding_rate", "symbol", "source"}
    assert expected.issubset(frame.columns)
    assert frame["funding_time"].is_monotonic_increasing
    assert frame["source"].eq("bybit").all()
