from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from src.features.indicators import TIMEFRAME_TO_DELTA


MARK_PRICE_WARNING = (
    "Backtest uses OHLC klines, not mark-price klines. For Binance Futures, stops, liquidation, "
    "and some risk mechanics can depend on mark price in production. Before paper/live execution, "
    "add mark-price klines or mark-price replay."
)


def write_markdown(path: Path, lines: list[str]) -> None:
    text = "\n".join(lines).strip() + "\n"
    path.write_text(text, encoding="utf-8")


def load_yaml_file(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return payload or {}


def load_json_file(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return payload or {}


def load_run_config(run_dir: Path) -> dict[str, Any]:
    normalized_path = run_dir / "config.normalized.yaml"
    snapshot_path = run_dir / "config.snapshot.yaml"
    if normalized_path.exists():
        return load_yaml_file(normalized_path)
    if snapshot_path.exists():
        return load_yaml_file(snapshot_path)
    return {}


def load_timeframe_delta(run_dir: Path, default: str = "4h"):
    config = load_run_config(run_dir)
    timeframe = config.get("timeframe", default)
    return TIMEFRAME_TO_DELTA.get(timeframe, TIMEFRAME_TO_DELTA[default])
