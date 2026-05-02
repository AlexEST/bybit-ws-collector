from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.reports.bybit_data_coverage import build_bybit_data_coverage_report


def test_bybit_data_coverage_detects_missing_mark_bars(tmp_path: Path) -> None:
    root = tmp_path / "bybit"
    (root / "klines").mkdir(parents=True, exist_ok=True)
    (root / "mark_klines").mkdir(parents=True, exist_ok=True)
    (root / "funding").mkdir(parents=True, exist_ok=True)

    times = pd.date_range("2024-01-01", periods=4, freq="4h", tz="UTC")
    last = pd.DataFrame(
        {
            "open_time": times,
            "open": [1, 1, 1, 1],
            "high": [1, 1, 1, 1],
            "low": [1, 1, 1, 1],
            "close": [1, 1, 1, 1],
            "volume": [1, 1, 1, 1],
            "close_time": times + pd.Timedelta(hours=4),
            "symbol": "BTCUSDT",
            "timeframe": "4h",
            "source": "last",
        }
    )
    mark = last.iloc[:3].copy()
    mark["source"] = "mark"
    funding = pd.DataFrame(
        {
            "funding_time": [times[0]],
            "funding_rate": [0.001],
            "symbol": ["BTCUSDT"],
            "source": ["bybit"],
        }
    )
    last.to_csv(root / "klines" / "BTCUSDT_4h.csv", index=False)
    mark.to_csv(root / "mark_klines" / "BTCUSDT_4h.csv", index=False)
    funding.to_csv(root / "funding" / "BTCUSDT_funding.csv", index=False)

    coverage, summary = build_bybit_data_coverage_report(symbol="BTCUSDT", timeframe="4h", data_root=root)
    assert len(coverage) == 4
    assert summary["missing_mark_bars"] == 1
    assert summary["matched_bars"] == 3
