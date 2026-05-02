from __future__ import annotations

import pandas as pd

from src.config_utils import normalize_config_payload
from src.research.common import apply_overrides, slice_dataframe
from src.research.validation import build_scenarios


def test_apply_overrides_updates_nested_payload() -> None:
    payload = {
        "execution": {"slippage_bps": 2.0},
        "strategy": {"donchian_window": 55},
    }

    updated = apply_overrides(
        payload,
        {
            "execution.slippage_bps": 5.0,
            "strategy.donchian_window": 70,
        },
    )

    assert payload["execution"]["slippage_bps"] == 2.0
    assert updated["execution"]["slippage_bps"] == 5.0
    assert updated["strategy"]["donchian_window"] == 70


def test_slice_dataframe_supports_exclusive_end() -> None:
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(
                [
                    "2024-01-01 00:00:00+00:00",
                    "2024-01-01 04:00:00+00:00",
                    "2024-01-01 08:00:00+00:00",
                ]
            ),
            "value": [1, 2, 3],
        }
    )

    sliced = slice_dataframe(
        df,
        time_column="timestamp",
        start="2024-01-01 00:00:00+00:00",
        end="2024-01-01 08:00:00+00:00",
        end_inclusive=False,
    )

    assert sliced["value"].tolist() == [1, 2]


def test_build_scenarios_expands_grid_config() -> None:
    scenarios = build_scenarios(
        {
            "grid": {
                "a": [1, 2],
                "b": [True],
            }
        }
    )

    assert len(scenarios) == 2
    assert scenarios[0]["name"] == "combo_001"


def test_normalize_config_payload_maps_risk_overlay_breakeven_schema() -> None:
    payload = {
        "risk_overlays": {
            "breakeven": {
                "enabled": True,
                "apply_to_long": False,
                "apply_to_short": True,
                "trigger_mfe_r": 1.25,
                "lock_profit_r": 0.25,
                "min_bars_before_activation": 3,
            }
        }
    }

    normalized = normalize_config_payload(payload)

    assert normalized["risk"]["breakeven_enabled"] is True
    assert normalized["risk"]["breakeven_apply_to_long"] is False
    assert normalized["risk"]["breakeven_apply_to_short"] is True
    assert normalized["risk"]["breakeven_trigger_mfe_r"] == 1.25
    assert normalized["risk"]["breakeven_lock_profit_r"] == 0.25
    assert normalized["risk"]["breakeven_min_bars_before_activation"] == 3
