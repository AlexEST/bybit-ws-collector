from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

REGIME_MA_DAYS = 40
HISTORY_START = pd.Timestamp("2023-01-01", tz="UTC")


def write_swinging_market(directory: Path) -> dict[str, Any]:
    """Write 240 days of 4h bars that swing every ten days; return a config that starts four months in.

    The config refers to the files by bare name, so run it from `directory`.
    """
    bar_count = 6 * 240
    rng = np.random.default_rng(3)
    swing = 0.15 * np.sin(np.arange(bar_count) * 2 * np.pi / 60)
    close = 100.0 * np.exp(0.0006 * np.arange(bar_count) + swing + rng.normal(0.0, 0.003, bar_count))
    open_ = np.concatenate([[100.0], close[:-1]])
    open_time = pd.date_range(HISTORY_START, periods=bar_count, freq="4h")
    pd.DataFrame(
        {
            "open_time": open_time,
            "open": open_,
            "high": np.maximum(open_, close) * 1.002,
            "low": np.minimum(open_, close) * 0.998,
            "close": close,
            "volume": 1.0,
            "close_time": open_time + pd.Timedelta(hours=4),
        }
    ).to_csv(directory / "klines.csv", index=False)
    pd.DataFrame(
        {"symbol": "TEST", "funding_time": open_time[::2], "funding_rate": 0.0001, "mark_price": np.nan}
    ).to_csv(directory / "funding.csv", index=False)
    return {
        "symbol": "TEST",
        "market": "synthetic",
        "timeframe": "4h",
        "start": "2023-05-01",
        "end": None,
        "data": {"klines_path": "klines.csv", "funding_path": "funding.csv"},
        "execution": {"initial_cash": 1000.0, "fee_rate": 0.0005, "slippage_bps": 5.0, "tick_size": 0.01},
        "strategy": {
            "regime_ma_window": REGIME_MA_DAYS,
            "donchian_window": 10,
            "atr_window": 10,
            "atr_multiplier": 2.0,
        },
        "report": {"run_name": "late_start", "save_processed_dataset": False},
    }


def write_yaml(name: str, payload: dict[str, Any]) -> Path:
    path = Path(name)
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    return path
