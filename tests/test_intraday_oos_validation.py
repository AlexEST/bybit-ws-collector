from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from src.research_intraday.intraday_oos_validation import run_oos_validation


def test_intraday_oos_validation_runs_and_marks_pass(tmp_path, monkeypatch) -> None:
    base_cfg = {
        "data": {"symbol": "BTCUSDT", "start": "2024-01-01", "end": "2024-12-31"},
        "strategy": {"name": "asian_session_breakout", "timeframe": "15m"},
        "portfolio": {"initial_equity": 5000, "risk_per_trade_pct": 0.5, "max_leverage": 2.0},
        "risk": {"risk_per_trade_pct": 0.5},
        "execution": {"slippage_bps": 5.0},
        "prop_rules": {"daily_drawdown_stop_pct": 4.0, "total_drawdown_stop_pct": 8.0},
    }
    base_path = tmp_path / "base.yaml"
    base_path.write_text(yaml.safe_dump(base_cfg, sort_keys=False), encoding="utf-8")

    ranking = pd.DataFrame(
        [
            {
                "combo_id": "combo_0001",
                "rejected": False,
                "base_config_path": str(base_path),
                "all_strategy_params": '{"name":"asian_session_breakout","timeframe":"15m"}',
                "risk_per_trade_pct": 0.5,
                "slippage_bps": 5.0,
            }
        ]
    )
    ranking_path = tmp_path / "candidate_ranking.csv"
    ranking.to_csv(ranking_path, index=False)

    counter = {"n": 0}

    def _fake_run(payload, run_root: str):  # noqa: ANN001
        counter["n"] += 1
        run_dir = Path(run_root) / f"fake_{counter['n']}"
        run_dir.mkdir(parents=True, exist_ok=True)
        metrics = {
            "strategy_name": "asian_session_breakout",
            "total_return_pct": 12.0,
            "target_reached": counter["n"] == 1,
            "days_to_reach_10pct_profit_target": 20 if counter["n"] == 1 else None,
            "profit_factor": 1.2,
            "max_drawdown_pct": -5.0,
            "max_daily_drawdown_pct": -2.0,
            "sharpe_ratio": 0.8,
            "number_of_trades": 40,
            "daily_dd_stop_count": 0,
            "total_dd_stop_triggered": False,
        }
        return run_dir, metrics

    monkeypatch.setattr("src.research_intraday.intraday_oos_validation.run_intraday_strategy_payload", _fake_run)
    out = run_oos_validation(ranking_path, top=1, run_root=str(tmp_path / "runs"))
    result = pd.read_csv(out / "oos_validation.csv")
    assert len(result) == 3
    assert bool(result["candidate_passed_oos"].iloc[0]) is True
