from __future__ import annotations

import time
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class BybitPublicClient:
    """Thin wrapper around public Bybit V5 market-data endpoints."""

    def __init__(self, base_url: str = "https://api.bybit.com", timeout: int = 30) -> None:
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

    def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        response = self.session.get(
            f"{self.base_url}{path}",
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if int(payload.get("retCode", -1)) != 0:
            raise RuntimeError(f"Bybit API error {payload.get('retCode')}: {payload.get('retMsg')}")
        result = payload.get("result", {})
        if not isinstance(result, dict):
            raise RuntimeError("Bybit API response missing result object")
        return result

    def get_klines(
        self,
        *,
        category: str,
        symbol: str,
        interval: str,
        start: int | None = None,
        end: int | None = None,
        limit: int = 1000,
    ) -> list[list[str]]:
        params: dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "interval": interval,
            "limit": limit,
        }
        if start is not None:
            params["start"] = start
        if end is not None:
            params["end"] = end
        result = self._get("/v5/market/kline", params)
        rows = result.get("list", [])
        return rows if isinstance(rows, list) else []

    def get_mark_price_klines(
        self,
        *,
        category: str,
        symbol: str,
        interval: str,
        start: int | None = None,
        end: int | None = None,
        limit: int = 1000,
    ) -> list[list[str]]:
        params: dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "interval": interval,
            "limit": limit,
        }
        if start is not None:
            params["start"] = start
        if end is not None:
            params["end"] = end
        result = self._get("/v5/market/mark-price-kline", params)
        rows = result.get("list", [])
        return rows if isinstance(rows, list) else []

    def get_funding_rates(
        self,
        *,
        category: str,
        symbol: str,
        end_time: int | None = None,
        start_time: int | None = None,
        limit: int = 200,
    ) -> list[dict[str, str]]:
        params: dict[str, Any] = {
            "category": category,
            "symbol": symbol,
            "limit": limit,
        }
        # Bybit docs note startTime-only requests are invalid.
        if end_time is not None:
            params["endTime"] = end_time
        if start_time is not None and end_time is not None:
            params["startTime"] = start_time
        result = self._get("/v5/market/funding/history", params)
        rows = result.get("list", [])
        return rows if isinstance(rows, list) else []

    def get_instruments_info(
        self,
        *,
        category: str,
        symbol: str,
    ) -> list[dict[str, Any]]:
        result = self._get("/v5/market/instruments-info", {"category": category, "symbol": symbol})
        rows = result.get("list", [])
        return rows if isinstance(rows, list) else []

    @staticmethod
    def polite_sleep(seconds: float = 0.15) -> None:
        time.sleep(seconds)

