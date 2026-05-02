from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


RAW_KLINE_COLUMNS = [
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "close_time",
    "quote_asset_volume",
    "number_of_trades",
    "taker_buy_base_volume",
    "taker_buy_quote_volume",
    "ignore",
]

MARK_KLINE_COLUMNS = [
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "close_time",
    "symbol",
    "timeframe",
    "source",
]


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def write_dataframe(df: pd.DataFrame, path: Path) -> Path:
    ensure_parent(path)
    df.to_csv(path, index=False)
    return path


def append_and_deduplicate(
    df: pd.DataFrame,
    path: Path,
    subset: list[str],
    sort_by: list[str] | None = None,
) -> pd.DataFrame:
    ensure_parent(path)
    if path.exists():
        existing = pd.read_csv(path)
        combined = pd.concat([existing, df], ignore_index=True)
    else:
        combined = df.copy()

    normalized_time_columns = set(subset)
    if sort_by:
        normalized_time_columns.update(sort_by)
    for column in normalized_time_columns:
        if column in combined.columns and "time" in column:
            parsed = pd.to_datetime(combined[column], utc=True, format="mixed", errors="coerce")
            if parsed.notna().any():
                combined[column] = parsed

    combined = combined.drop_duplicates(subset=subset, keep="last")
    if sort_by:
        combined = combined.sort_values(sort_by).reset_index(drop=True)
    combined.to_csv(path, index=False)
    return combined


def save_json(payload: dict[str, Any], path: Path) -> Path:
    ensure_parent(path)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
    return path


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_klines(path: Path, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Klines file not found: {path}")

    df = pd.read_csv(path)
    numeric_columns = [column for column in RAW_KLINE_COLUMNS if column not in {"open_time", "close_time"}]
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    df["open_time"] = pd.to_datetime(df["open_time"], utc=True, format="mixed")
    df["close_time"] = pd.to_datetime(df["close_time"], utc=True, format="mixed")
    df = df.sort_values("open_time").reset_index(drop=True)

    if start:
        start_ts = pd.Timestamp(start, tz="UTC")
        df = df[df["open_time"] >= start_ts]
    if end:
        end_ts = pd.Timestamp(end, tz="UTC")
        df = df[df["open_time"] <= end_ts]

    return df.reset_index(drop=True)


def load_funding(path: Path, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Funding file not found: {path}")

    df = pd.read_csv(path)
    if df.empty:
        return df

    df["funding_time"] = pd.to_datetime(df["funding_time"], utc=True, format="mixed").dt.floor("s")
    for column in ("funding_rate", "mark_price"):
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.drop_duplicates(subset=["symbol", "funding_time"], keep="last")
    df = df.sort_values("funding_time").reset_index(drop=True)
    if start:
        start_ts = pd.Timestamp(start, tz="UTC")
        df = df[df["funding_time"] >= start_ts]
    if end:
        end_ts = pd.Timestamp(end, tz="UTC")
        df = df[df["funding_time"] <= end_ts]

    return df.reset_index(drop=True)


def load_mark_klines(path: Path, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Mark klines file not found: {path}")

    df = pd.read_csv(path)
    if df.empty:
        return pd.DataFrame(columns=MARK_KLINE_COLUMNS)

    if "timeframe" in df.columns and "interval" not in df.columns:
        df = df.rename(columns={"timeframe": "interval"})
    if "interval" in df.columns and "timeframe" not in df.columns:
        df["timeframe"] = df["interval"]
    if "source" not in df.columns:
        df["source"] = "mark"

    for column in ("open", "high", "low", "close"):
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    for column in ("open_time", "close_time"):
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], utc=True, format="mixed")

    df = df.sort_values("open_time").reset_index(drop=True)
    if start:
        start_ts = pd.Timestamp(start, tz="UTC")
        df = df[df["open_time"] >= start_ts]
    if end:
        end_ts = pd.Timestamp(end, tz="UTC")
        df = df[df["open_time"] <= end_ts]

    ordered_columns = [column for column in MARK_KLINE_COLUMNS if column in df.columns]
    return df[ordered_columns].reset_index(drop=True)
