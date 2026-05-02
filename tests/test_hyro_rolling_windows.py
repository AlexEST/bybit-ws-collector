from __future__ import annotations

import pandas as pd

from src.challenge.hyro_simulator import generate_challenge_windows


def test_rolling_windows_generation() -> None:
    windows = generate_challenge_windows(
        start=pd.Timestamp("2024-01-01T00:00:00Z"),
        end=pd.Timestamp("2024-10-01T00:00:00Z"),
        mode="rolling_windows",
        window_months=3,
        step_months=1,
    )
    assert len(windows) > 0
    assert windows[0].window_id == "window_001"
    assert windows[0].start == pd.Timestamp("2024-01-01T00:00:00Z")
