from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


@dataclass(frozen=True)
class SymbolMetadata:
    symbol: str
    base_asset: str
    quote_asset: str
    tick_size: float
    step_size: float


class BinanceFuturesClient:
    """Thin wrapper around public Binance USD-M Futures market-data endpoints."""

    def __init__(self, base_url: str = "https://fapi.binance.com", timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

        retries = Retry(
            total=5,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        response = self.session.get(
            f"{self.base_url}{path}",
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        return payload

    def get_klines(
        self,
        symbol: str,
        interval: str,
        start_time: int | None = None,
        end_time: int | None = None,
        limit: int = 1500,
    ) -> list[list[Any]]:
        params: dict[str, Any] = {"symbol": symbol, "interval": interval, "limit": limit}
        if start_time is not None:
            params["startTime"] = start_time
        if end_time is not None:
            params["endTime"] = end_time
        return self._get("/fapi/v1/klines", params=params)

    def get_mark_price_klines(
        self,
        symbol: str,
        interval: str,
        start_time: int | None = None,
        end_time: int | None = None,
        limit: int = 1500,
    ) -> list[list[Any]]:
        params: dict[str, Any] = {"symbol": symbol, "interval": interval, "limit": limit}
        if start_time is not None:
            params["startTime"] = start_time
        if end_time is not None:
            params["endTime"] = end_time
        return self._get("/fapi/v1/markPriceKlines", params=params)

    def get_funding_rates(
        self,
        symbol: str,
        start_time: int | None = None,
        end_time: int | None = None,
        limit: int = 1000,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"symbol": symbol, "limit": limit}
        if start_time is not None:
            params["startTime"] = start_time
        if end_time is not None:
            params["endTime"] = end_time
        return self._get("/fapi/v1/fundingRate", params=params)

    def get_symbol_metadata(self, symbol: str) -> SymbolMetadata:
        payload = self._get("/fapi/v1/exchangeInfo")
        for item in payload.get("symbols", []):
            if item.get("symbol") != symbol:
                continue
            tick_size = 0.0
            step_size = 0.0
            for filter_item in item.get("filters", []):
                if filter_item.get("filterType") == "PRICE_FILTER":
                    tick_size = float(filter_item["tickSize"])
                if filter_item.get("filterType") == "LOT_SIZE":
                    step_size = float(filter_item["stepSize"])
            return SymbolMetadata(
                symbol=symbol,
                base_asset=item["baseAsset"],
                quote_asset=item["quoteAsset"],
                tick_size=tick_size,
                step_size=step_size,
            )
        raise ValueError(f"Symbol {symbol} not found in Binance exchange info")

    @staticmethod
    def polite_sleep(seconds: float = 0.15) -> None:
        time.sleep(seconds)
