from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.data.storage import append_and_deduplicate


INTRADAY_TIMEFRAME_TO_DELTA = {
    "5m": pd.Timedelta(minutes=5),
    "15m": pd.Timedelta(minutes=15),
    "1h": pd.Timedelta(hours=1),
    "4h": pd.Timedelta(hours=4),
    "1d": pd.Timedelta(days=1),
}


def normalize_symbol(symbol: str) -> str:
    cleaned = symbol.replace("/", "").replace(":", "").replace("-", "").upper()
    if cleaned.endswith("USDTUSDT"):
        return "BTCUSDT"
    if cleaned in {"BTCUSDT", "BTCUSDTUSDT"}:
        return "BTCUSDT"
    if "BTC" in cleaned and "USDT" in cleaned:
        return "BTCUSDT"
    return cleaned


def parse_timeframes(raw: list[str]) -> list[str]:
    merged = ",".join(raw)
    values = [item.strip().lower() for item in merged.split(",") if item.strip()]
    unsupported = [item for item in values if item not in INTRADAY_TIMEFRAME_TO_DELTA]
    if unsupported:
        raise ValueError(f"Unsupported timeframes: {unsupported}")
    if not values:
        raise ValueError("At least one timeframe is required")
    return values


def timeframe_to_delta(timeframe: str) -> pd.Timedelta:
    if timeframe not in INTRADAY_TIMEFRAME_TO_DELTA:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    return INTRADAY_TIMEFRAME_TO_DELTA[timeframe]


def output_path(data_root: Path, symbol: str, timeframe: str) -> Path:
    return data_root / "ohlcv" / f"{normalize_symbol(symbol)}_{timeframe}.csv"


def normalize_ohlcv_rows(
    rows: list[list[float | int]],
    *,
    symbol: str,
    timeframe: str,
    exchange: str,
    source: str,
) -> pd.DataFrame:
    output_columns = ["timestamp", "open", "high", "low", "close", "volume", "symbol", "timeframe", "exchange", "source"]
    columns = ["timestamp_ms", "open", "high", "low", "close", "volume"]
    if not rows:
        return pd.DataFrame(columns=output_columns)
    frame = pd.DataFrame(rows, columns=columns)
    frame["timestamp"] = pd.to_datetime(pd.to_numeric(frame["timestamp_ms"], errors="coerce"), unit="ms", utc=True).dt.tz_localize(None)
    for column in ("open", "high", "low", "close", "volume"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["symbol"] = normalize_symbol(symbol)
    frame["timeframe"] = timeframe
    frame["exchange"] = exchange.lower()
    frame["source"] = source
    frame = frame.drop(columns=["timestamp_ms"])
    frame = frame.sort_values("timestamp").reset_index(drop=True)
    return frame[output_columns]


def save_ohlcv(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    return append_and_deduplicate(
        df=df,
        path=path,
        subset=["timestamp", "symbol", "timeframe", "exchange", "source"],
        sort_by=["timestamp"],
    )


def load_ohlcv(path: Path, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"OHLCV file not found: {path}")
    frame = pd.read_csv(path)
    if frame.empty:
        return frame
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    for column in ("open", "high", "low", "close", "volume"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.sort_values("timestamp").drop_duplicates(subset=["timestamp"], keep="last")
    if start is not None:
        frame = frame[frame["timestamp"] >= pd.Timestamp(start, tz="UTC")]
    if end is not None:
        frame = frame[frame["timestamp"] <= pd.Timestamp(end, tz="UTC")]
    return frame.reset_index(drop=True)


def detect_missing_candles(frame: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(columns=["gap_start", "gap_end", "expected_delta_minutes", "observed_delta_minutes"])
    delta = timeframe_to_delta(timeframe)
    ordered = frame.sort_values("timestamp").reset_index(drop=True)
    diffs = ordered["timestamp"].diff()
    gaps = diffs[diffs > delta]
    rows: list[dict[str, Any]] = []
    for index, observed in gaps.items():
        rows.append(
            {
                "gap_start": ordered.at[index - 1, "timestamp"],
                "gap_end": ordered.at[index, "timestamp"],
                "expected_delta_minutes": delta.total_seconds() / 60.0,
                "observed_delta_minutes": observed.total_seconds() / 60.0,
            }
        )
    return pd.DataFrame(rows)


def read_coverage(path: Path) -> tuple[pd.Timestamp | None, pd.Timestamp | None]:
    if not path.exists():
        return None, None
    frame = pd.read_csv(path, usecols=["timestamp"])
    if frame.empty:
        return None, None
    timestamps = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    return pd.Timestamp(timestamps.min()), pd.Timestamp(timestamps.max())


def write_json(payload: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
