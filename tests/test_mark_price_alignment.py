from __future__ import annotations

import pandas as pd

from src.reports.mark_price_alignment import build_alignment_frame


def test_mark_and_last_klines_align_by_timestamp() -> None:
    timestamps = pd.to_datetime(
        [
            "2024-01-01 00:00:00+00:00",
            "2024-01-01 04:00:00+00:00",
        ]
    )
    last_bars = pd.DataFrame(
        {
            "open_time": timestamps,
            "open": [100.0, 101.0],
            "high": [102.0, 103.0],
            "low": [99.0, 100.0],
            "close": [101.0, 102.0],
        }
    )
    mark_bars = pd.DataFrame(
        {
            "open_time": timestamps,
            "open": [100.1, 101.1],
            "high": [102.1, 103.2],
            "low": [98.9, 99.9],
            "close": [100.9, 101.8],
        }
    )

    alignment = build_alignment_frame(last_bars, mark_bars)

    assert len(alignment) == 2
    assert alignment["timestamp"].tolist() == timestamps.tolist()
    assert "close_diff_pct" in alignment.columns
