from __future__ import annotations

from unittest.mock import patch

from src.data.bybit.bybit_client import BybitPublicClient


def test_bybit_client_methods_use_public_endpoints() -> None:
    client = BybitPublicClient()
    with patch.object(
        client,
        "_get",
        side_effect=[
            {"list": [["1", "2", "3", "4", "5", "6", "7"]]},
            {"list": [["1", "2", "3", "4", "5"]]},
            {"list": [{"symbol": "BTCUSDT", "fundingRate": "0.001", "fundingRateTimestamp": "1"}]},
            {"list": [{"symbol": "BTCUSDT"}]},
        ],
    ) as mocked:
        klines = client.get_klines(category="linear", symbol="BTCUSDT", interval="240")
        mark = client.get_mark_price_klines(category="linear", symbol="BTCUSDT", interval="240")
        funding = client.get_funding_rates(category="linear", symbol="BTCUSDT")
        instruments = client.get_instruments_info(category="linear", symbol="BTCUSDT")

    assert len(klines) == 1
    assert len(mark) == 1
    assert len(funding) == 1
    assert len(instruments) == 1
    assert mocked.call_count == 4
