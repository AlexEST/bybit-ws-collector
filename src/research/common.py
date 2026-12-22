from __future__ import annotations

import copy
import itertools
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from src.backtest.run_backtest import load_config_payload
from src.data.source_resolver import resolve_data_source_paths
from src.data.storage import load_funding, load_klines, load_mark_klines


def set_nested(payload: dict[str, Any], dotted_key: str, value: Any) -> None:
    parts = dotted_key.split(".")
    cursor = payload
    for part in parts[:-1]:
        if part not in cursor or not isinstance(cursor[part], dict):
            cursor[part] = {}
        cursor = cursor[part]
    cursor[parts[-1]] = value


def apply_overrides(payload: dict[str, Any], overrides: dict[str, Any]) -> dict[str, Any]:
    updated = copy.deepcopy(payload)
    for dotted_key, value in overrides.items():
        set_nested(updated, dotted_key, value)
    return updated


def iter_grid(grid: dict[str, list[Any]]) -> list[dict[str, Any]]:
    keys = list(grid.keys())
    values = [grid[key] for key in keys]
    combinations: list[dict[str, Any]] = []
    for variant in itertools.product(*values):
        combinations.append(dict(zip(keys, variant, strict=True)))
    return combinations


def load_base_data(base_config_path: Path) -> tuple[dict[str, Any], pd.DataFrame, pd.DataFrame, pd.DataFrame | None]:
    """Load all stored history up to the config end. Callers pick their window and its warm-up."""
    config_payload = resolve_data_source_paths(load_config_payload(base_config_path))
    klines = load_klines(
        Path(config_payload["data"]["klines_path"]),
        end=config_payload.get("end"),
    )
    funding = load_funding(
        Path(config_payload["data"]["funding_path"]),
        end=config_payload.get("end"),
    )
    mark_bars = None
    mark_path = config_payload.get("data", {}).get("mark_klines_path")
    if mark_path:
        mark_path_obj = Path(mark_path)
        if mark_path_obj.exists():
            mark_bars = load_mark_klines(
                mark_path_obj,
                end=config_payload.get("end"),
            )
    return config_payload, klines, funding, mark_bars


def to_utc_timestamp(value: str | pd.Timestamp | None) -> pd.Timestamp | None:
    if value is None or value == "":
        return None
    timestamp = pd.Timestamp(value)
    if timestamp.tzinfo is None:
        return timestamp.tz_localize("UTC")
    return timestamp.tz_convert("UTC")


def slice_dataframe(
    df: pd.DataFrame,
    time_column: str,
    start: str | pd.Timestamp | None,
    end: str | pd.Timestamp | None,
    *,
    end_inclusive: bool,
) -> pd.DataFrame:
    sliced = df.copy()
    start_ts = to_utc_timestamp(start)
    end_ts = to_utc_timestamp(end)
    if start_ts is not None:
        sliced = sliced[sliced[time_column] >= start_ts]
    if end_ts is not None:
        if end_inclusive:
            sliced = sliced[sliced[time_column] <= end_ts]
        else:
            sliced = sliced[sliced[time_column] < end_ts]
    return sliced.reset_index(drop=True)


@dataclass(frozen=True)
class MarketFrames:
    bars: pd.DataFrame
    funding: pd.DataFrame
    mark_bars: pd.DataFrame | None

    def between(self, start: pd.Timestamp | None, end: str | pd.Timestamp | None, *, end_inclusive: bool) -> MarketFrames:
        def cut(frame: pd.DataFrame, time_column: str) -> pd.DataFrame:
            return slice_dataframe(frame, time_column, start, end, end_inclusive=end_inclusive)

        mark_bars = None if self.mark_bars is None else cut(self.mark_bars, "open_time")
        return MarketFrames(cut(self.bars, "open_time"), cut(self.funding, "funding_time"), mark_bars)


def slugify(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("_").lower()


def isoformat_or_none(value: pd.Timestamp | None) -> str | None:
    if value is None:
        return None
    return value.isoformat()


def to_builtin(value: Any) -> Any:
    if hasattr(value, "item"):
        try:
            return value.item()
        except ValueError:
            return value
    return value
