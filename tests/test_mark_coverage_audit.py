from __future__ import annotations

import pandas as pd

from src.reports.mark_coverage_audit import _build_summary, _coverage_frame


def test_mark_coverage_audit_detects_missing_mark_bars() -> None:
    timestamps = pd.to_datetime(
        [
            "2024-01-01 00:00:00+00:00",
            "2024-01-01 04:00:00+00:00",
            "2024-01-01 08:00:00+00:00",
            "2024-01-01 12:00:00+00:00",
        ]
    )
    last_bars = pd.DataFrame(
        {
            "open_time": timestamps,
            "open": [1, 2, 3, 4],
            "high": [2, 3, 4, 5],
            "low": [0, 1, 2, 3],
            "close": [1.5, 2.5, 3.5, 4.5],
        }
    )
    mark_bars = pd.DataFrame(
        {
            "open_time": timestamps[2:],
            "open": [3.0, 4.0],
            "high": [4.0, 5.0],
            "low": [2.0, 3.0],
            "close": [3.5, 4.5],
        }
    )
    frame = _coverage_frame(last_bars, mark_bars)
    summary = _build_summary(frame, last_bars, mark_bars, run_dir=None, timeframe="4h")

    assert summary["missing_mark_bars"] == 2
    assert summary["fallback_bars"] == 2
    assert summary["recommended_strict_start_date"] == "2024-01-01"
