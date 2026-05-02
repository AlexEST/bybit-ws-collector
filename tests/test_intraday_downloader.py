from __future__ import annotations

import pandas as pd

from src.research_intraday.ccxt_bybit_downloader import _resolve_symbol
from src.research_intraday.intraday_storage import normalize_ohlcv_rows


def test_ccxt_downloader_normalizes_ohlcv_schema() -> None:
    rows = [[1704067200000, 42000, 42100, 41950, 42050, 100.0]]
    frame = normalize_ohlcv_rows(rows, symbol="BTC/USDT:USDT", timeframe="5m", exchange="bybit", source="ccxt")
    assert list(frame.columns) == ["timestamp", "open", "high", "low", "close", "volume", "symbol", "timeframe", "exchange", "source"]
    assert frame.iloc[0]["symbol"] == "BTCUSDT"
    assert frame.iloc[0]["timeframe"] == "5m"
    assert pd.Timestamp(frame.iloc[0]["timestamp"], tz="UTC").year == 2024


def test_resolve_symbol_prefers_linear_swap() -> None:
    markets = {
        "BTC/USDT:USDT": {"base": "BTC", "quote": "USDT", "swap": True},
        "BTC/USDT": {"base": "BTC", "quote": "USDT", "swap": False},
    }
    assert _resolve_symbol(markets, "BTC/USDT:USDT") == "BTC/USDT:USDT"
