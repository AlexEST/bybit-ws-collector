from __future__ import annotations

import pandas as pd

from src.research.cost_aware_ranking import build_cost_aware_ranking


def test_cost_aware_ranking_penalizes_zero_slippage_only_profiles() -> None:
    summary = pd.DataFrame(
        {
            "config_name": [
                "fragile",
                "fragile",
                "fragile",
                "robust",
                "robust",
                "robust",
            ],
            "fee_bps": [5.0, 5.0, 5.0, 5.0, 5.0, 5.0],
            "slippage_bps": [0.0, 5.0, 10.0, 0.0, 5.0, 10.0],
            "cagr": [0.3, -0.2, -0.3, 0.15, 0.12, 0.1],
            "sharpe": [1.0, -0.2, -0.3, 0.8, 0.7, 0.6],
            "max_drawdown": [-0.2, -0.4, -0.5, -0.25, -0.28, -0.3],
        }
    )

    ranking = build_cost_aware_ranking(summary)
    all_costs = ranking[ranking["segment"] == "all_costs"].set_index("config_name")
    assert all_costs.loc["fragile", "cost_fragility_penalty"] > all_costs.loc["robust", "cost_fragility_penalty"]
    assert all_costs.loc["fragile", "score"] < all_costs.loc["robust", "score"]
