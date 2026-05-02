from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

from src.challenge.hyro_sweep import run_hyro_sweep


def test_challenge_execution_stress_outputs_pass_rate_fields(tmp_path, monkeypatch) -> None:
    base_config = tmp_path / "base.yaml"
    base_config.write_text(yaml.safe_dump({"portfolio": {"risk_per_trade_pct": 1.0}}, sort_keys=False), encoding="utf-8")
    cfg = {
        "base_config": str(base_config),
        "grid": {
            "execution.slippage_bps": [5.0, 10.0],
            "portfolio.risk_per_trade_pct": [0.75],
        },
        "report": {"output_name": "stress", "summary_csv_name": "challenge_execution_stress.csv"},
    }
    config_path = tmp_path / "stress.yaml"
    config_path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")

    def _fake_run(payload, run_root: str):  # noqa: ANN001
        run_dir = Path(run_root) / payload["report"]["run_name"]
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "hyro_summary.json").write_text(
            json.dumps(
                {
                    "windows_tested": 5,
                    "phase1_pass_rate": 0.2,
                    "phase2_pass_rate": 0.1,
                    "full_two_step_pass_rate": 0.05,
                    "rule_breach_rate": 0.02,
                }
            ),
            encoding="utf-8",
        )
        pd.DataFrame([{"window_id": "w1", "breach_reason": "", "max_daily_dd_usage_pct": 0.4, "max_loss_usage_pct": 0.3, "total_return": 0.1, "trades": 3, "profit_factor": 1.1}]).to_csv(
            run_dir / "rolling_windows.csv",
            index=False,
        )
        pd.DataFrame(columns=["window_id", "rule"]).to_csv(run_dir / "rule_breaches.csv", index=False)
        return run_dir

    monkeypatch.setattr("src.challenge.hyro_sweep.run_hyro_backtest_payload", _fake_run)
    out = run_hyro_sweep(config_path)
    stress = pd.read_csv(out / "challenge_execution_stress.csv")
    assert "phase1_pass_rate" in stress.columns
    assert "phase2_pass_rate" in stress.columns
    assert "full_two_step_pass_rate" in stress.columns
