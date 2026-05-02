from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.data.fetch_klines import INTERVAL_TO_MS
from src.data.storage import append_and_deduplicate


TIMEFRAME_TO_BYBIT_INTERVAL = {
    "1m": "1",
    "3m": "3",
    "5m": "5",
    "15m": "15",
    "30m": "30",
    "1h": "60",
    "2h": "120",
    "4h": "240",
    "6h": "360",
    "12h": "720",
    "1d": "D",
}


def parse_timestamp(value: str | None) -> int | None:
    if not value:
        return None
    return int(pd.Timestamp(value, tz="UTC").timestamp() * 1000)


def parse_timeframes(raw: list[str]) -> list[str]:
    merged = ",".join(raw)
    values = [item.strip() for item in merged.split(",") if item.strip()]
    normalized: list[str] = []
    for value in values:
        if value == "1":
            # PowerShell can coerce unquoted "1d" to numeric 1.
            normalized.append("1d")
        else:
            normalized.append(value)
    values = normalized
    if not values:
        raise ValueError("At least one timeframe must be provided")
    unsupported = [item for item in values if item not in TIMEFRAME_TO_BYBIT_INTERVAL]
    if unsupported:
        raise ValueError(f"Unsupported timeframe(s): {unsupported}")
    return values


def to_bybit_interval(timeframe: str) -> str:
    if timeframe not in TIMEFRAME_TO_BYBIT_INTERVAL:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    return TIMEFRAME_TO_BYBIT_INTERVAL[timeframe]


def normalize_bybit_kline_rows(rows: list[list[str]], *, symbol: str, timeframe: str, source: str) -> pd.DataFrame:
    if source not in {"last", "mark"}:
        raise ValueError(f"Unsupported source: {source}")
    if not rows:
        return pd.DataFrame(
            columns=[
                "open_time",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "close_time",
                "symbol",
                "timeframe",
                "source",
            ]
        )

    if source == "last":
        frame = pd.DataFrame(
            rows,
            columns=["open_time_ms", "open", "high", "low", "close", "volume", "turnover"],
        )
    else:
        frame = pd.DataFrame(rows, columns=["open_time_ms", "open", "high", "low", "close"])
        frame["volume"] = pd.NA

    frame["open_time_ms"] = pd.to_numeric(frame["open_time_ms"], errors="coerce")
    frame["open_time"] = pd.to_datetime(frame["open_time_ms"], unit="ms", utc=True)
    frame["close_time"] = frame["open_time"] + pd.to_timedelta(INTERVAL_TO_MS[timeframe], unit="ms")
    for column in ("open", "high", "low", "close", "volume"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["symbol"] = symbol
    frame["timeframe"] = timeframe
    frame["source"] = source
    return frame[
        [
            "open_time",
            "open",
            "high",
            "low",
            "close",
            "volume",
            "close_time",
            "symbol",
            "timeframe",
            "source",
        ]
    ].sort_values("open_time")


def normalize_bybit_funding_rows(rows: list[dict[str, str]], *, symbol: str) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=["funding_time", "funding_rate", "symbol", "source", "mark_price"])

    frame = pd.DataFrame(rows)
    frame = frame.rename(columns={"fundingRate": "funding_rate", "fundingRateTimestamp": "funding_time_ms"})
    frame["funding_time_ms"] = pd.to_numeric(frame["funding_time_ms"], errors="coerce")
    frame["funding_time"] = pd.to_datetime(frame["funding_time_ms"], unit="ms", utc=True).dt.floor("s")
    frame["funding_rate"] = pd.to_numeric(frame["funding_rate"], errors="coerce")
    frame["symbol"] = frame.get("symbol", pd.Series([symbol] * len(frame))).fillna(symbol)
    frame["source"] = "bybit"
    # Keep mark_price for engine compatibility.
    frame["mark_price"] = pd.NA
    return frame[["funding_time", "funding_rate", "symbol", "source", "mark_price"]].sort_values("funding_time")


def save_bybit_klines(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    return append_and_deduplicate(
        df=df,
        path=path,
        subset=["symbol", "timeframe", "open_time", "source"],
        sort_by=["open_time"],
    )


def save_bybit_funding(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    return append_and_deduplicate(
        df=df,
        path=path,
        subset=["symbol", "funding_time"],
        sort_by=["funding_time"],
    )
