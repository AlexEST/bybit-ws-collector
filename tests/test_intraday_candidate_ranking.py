from __future__ import annotations

import pandas as pd

from src.research_intraday.intraday_candidate_ranking import rank_candidates


def test_candidate_ranking_rejects_dd_stop_candidates(tmp_path) -> None:
    sweep = pd.DataFrame(
        [
            {
                "combo_id": "ok",
                "strategy_name": "x",
                "total_return_pct": 12.0,
                "win_rate_pct": 50.0,
                "profit_factor": 1.3,
                "max_drawdown_pct": -5.0,
                "max_daily_drawdown_pct": -2.0,
                "average_rr_achieved": 1.1,
                "number_of_trades": 50,
                "sharpe_ratio": 0.8,
                "days_to_reach_10pct_profit_target": 40,
                "target_reached": True,
                "daily_dd_stop_count": 0,
                "total_dd_stop_triggered": False,
                "fees_total": 10.0,
                "slippage_bps": 10.0,
            },
            {
                "combo_id": "bad",
                "strategy_name": "x",
                "total_return_pct": 30.0,
                "win_rate_pct": 60.0,
                "profit_factor": 1.5,
                "max_drawdown_pct": -12.0,
                "max_daily_drawdown_pct": -6.0,
                "average_rr_achieved": 1.3,
                "number_of_trades": 50,
                "sharpe_ratio": 1.0,
                "days_to_reach_10pct_profit_target": 5,
                "target_reached": True,
                "daily_dd_stop_count": 1,
                "total_dd_stop_triggered": True,
                "fees_total": 20.0,
                "slippage_bps": 10.0,
            },
        ]
    )
    path = tmp_path / "sweep_results.csv"
    sweep.to_csv(path, index=False)
    out = rank_candidates(path)
    ranked = pd.read_csv(out / "candidate_ranking.csv")
    bad = ranked[ranked["combo_id"] == "bad"].iloc[0]
    assert bool(bad["rejected"]) is True
