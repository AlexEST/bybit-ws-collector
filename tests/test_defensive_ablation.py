from __future__ import annotations

from pathlib import Path

import yaml

from src.research.validation import build_scenarios


def test_defensive_ablation_config_builds_all_scenarios() -> None:
    path = Path("configs/validation/btc_defensive_ablation.yaml")
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    scenarios = build_scenarios(payload)
    names = {scenario["name"] for scenario in scenarios}

    expected = {
        "baseline",
        "breakeven_only",
        "atr_size_scaling_only",
        "funding_cap_only",
        "cooldown_only",
        "breakeven_plus_atr_size",
        "breakeven_plus_cooldown",
        "full_defensive_combo",
    }
    assert names == expected
