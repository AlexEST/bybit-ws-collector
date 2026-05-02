from __future__ import annotations

import copy
from pathlib import Path
from typing import Any


def _as_text(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def resolve_data_source_paths(config_payload: dict[str, Any]) -> dict[str, Any]:
    """
    Fill data-source paths from exchange metadata when explicit paths are not provided.

    Backward compatible:
    - Existing configs with explicit klines_path/funding_path/mark_klines_path are unchanged.
    - New configs can define data.exchange/data.market_type/data.symbol/data.signal_timeframe.
    """
    payload = copy.deepcopy(config_payload)
    data = payload.setdefault("data", {})

    exchange = _as_text(data.get("exchange")) or _as_text(payload.get("exchange"))
    symbol = _as_text(data.get("symbol")) or _as_text(payload.get("symbol")) or "BTCUSDT"
    timeframe = _as_text(data.get("signal_timeframe")) or _as_text(payload.get("timeframe")) or "4h"

    if _as_text(data.get("signal_timeframe")) is not None:
        payload["timeframe"] = timeframe
    elif "timeframe" not in payload:
        payload["timeframe"] = timeframe
    if _as_text(data.get("symbol")) is not None:
        payload["symbol"] = symbol
    elif "symbol" not in payload:
        payload["symbol"] = symbol

    # Map nested start/end to top-level for legacy engine config.
    if data.get("start") is not None and payload.get("start") is None:
        payload["start"] = data.get("start")
    if data.get("end") is not None and payload.get("end") is None:
        payload["end"] = data.get("end")

    if data.get("klines_path") and data.get("funding_path"):
        return payload

    if exchange is None:
        return payload
    exchange = exchange.lower()

    if exchange == "binance":
        data.setdefault("klines_path", f"data/raw/klines/{symbol}_{timeframe}.csv")
        data.setdefault("funding_path", f"data/raw/funding/{symbol}_funding.csv")
        mark_default = Path(f"data/raw/mark_klines/{symbol}_{timeframe}.csv")
        if "mark_klines_path" not in data and mark_default.exists():
            data["mark_klines_path"] = str(mark_default)
        payload.setdefault("market", "binance_usdm_futures")
    elif exchange == "bybit":
        data.setdefault("klines_path", f"data/raw/bybit/klines/{symbol}_{timeframe}.csv")
        data.setdefault("funding_path", f"data/raw/bybit/funding/{symbol}_funding.csv")
        mark_default = Path(f"data/raw/bybit/mark_klines/{symbol}_{timeframe}.csv")
        if "mark_klines_path" not in data and mark_default.exists():
            data["mark_klines_path"] = str(mark_default)
        payload.setdefault("market", "bybit_linear_futures")
    return payload
