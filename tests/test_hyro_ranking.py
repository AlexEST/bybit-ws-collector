from __future__ import annotations

import pandas as pd

from src.challenge.hyro_ranking import run_hyro_ranking


def test_expected_utility_penalizes_high_breach_rate(tmp_path) -> None:
    sweep = pd.DataFrame(
        [
            {
                "combo_id": "safe",
                "full_two_step_pass_rate": 0.06,
                "phase1_pass_rate": 0.20,
                "rule_breach_rate": 0.02,
                "daily_dd_breach_rate": 0.0,
                "max_loss_breach_rate": 0.0,
                "median_max_daily_dd_usage_pct": 0.40,
                "median_max_loss_usage_pct": 0.30,
            },
            {
                "combo_id": "fragile",
                "full_two_step_pass_rate": 0.10,
                "phase1_pass_rate": 0.30,
                "rule_breach_rate": 0.30,
                "daily_dd_breach_rate": 0.20,
                "max_loss_breach_rate": 0.10,
                "median_max_daily_dd_usage_pct": 0.90,
                "median_max_loss_usage_pct": 0.80,
            },
        ]
    )
    sweep_path = tmp_path / "sweep_results.csv"
    sweep.to_csv(sweep_path, index=False)
    output = run_hyro_ranking(sweep_path)
    ranked = pd.read_csv(output / "hyro_expected_utility_ranking.csv")
    assert ranked.iloc[0]["combo_id"] == "safe"
    assert ranked.loc[ranked["combo_id"] == "safe", "conservative_score"].iloc[0] > ranked.loc[
        ranked["combo_id"] == "fragile", "conservative_score"
    ].iloc[0]
