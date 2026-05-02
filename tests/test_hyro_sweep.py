from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

from src.challenge.hyro_sweep import run_hyro_sweep


def _write_fake_combo_run(run_dir: Path, *, full_pass_rate: float) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "windows_tested": 4,
        "phase1_pass_rate": 0.50,
        "phase2_pass_rate": 0.25,
        "full_two_step_pass_rate": full_pass_rate,
        "rule_breach_rate": 0.05,
    }
    (run_dir / "hyro_summary.json").write_text(json.dumps(summary), encoding="utf-8")
    rolling = pd.DataFrame(
        [
            {"window_id": "w1", "breach_reason": "", "phase1_days_to_target": 20, "phase2_days_to_target": 35, "max_daily_dd_usage_pct": 0.4, "max_loss_usage_pct": 0.3, "total_return": 0.1, "trades": 10, "profit_factor": 1.1},
            {"window_id": "w2", "breach_reason": "target_not_reached", "phase1_days_to_target": pd.NA, "phase2_days_to_target": pd.NA, "max_daily_dd_usage_pct": 0.5, "max_loss_usage_pct": 0.4, "total_return": -0.05, "trades": 8, "profit_factor": 0.9},
        ]
    )
    rolling.to_csv(run_dir / "rolling_windows.csv", index=False)
    breaches = pd.DataFrame([{"window_id": "w2", "rule": "daily_drawdown_breach"}])
    breaches.to_csv(run_dir / "rule_breaches.csv", index=False)


def test_hyro_sweep_creates_expected_combinations(tmp_path, monkeypatch) -> None:
    base_config = tmp_path / "base.yaml"
    sweep_config = tmp_path / "sweep.yaml"
    base_payload = {
        "portfolio": {"risk_per_trade_pct": 0.5, "max_leverage": 1.0},
        "strategy": {"donchian_window": 55, "atr_multiplier": 3.0},
        "challenge_simulation": {"window_months": 6, "step_months": 1},
        "rules": {"daily_drawdown_mode": "standard_trailing"},
    }
    base_config.write_text(yaml.safe_dump(base_payload, sort_keys=False), encoding="utf-8")
    sweep_payload = {
        "base_config": str(base_config),
        "grid": {
            "portfolio.risk_per_trade_pct": [0.5, 1.0],
            "strategy.donchian_n": [20, 40],
        },
        "report": {"output_name": "unit_sweep"},
    }
    sweep_config.write_text(yaml.safe_dump(sweep_payload, sort_keys=False), encoding="utf-8")

    call_index = {"n": 0}

    def _fake_run(payload, run_root: str):  # noqa: ANN001
        call_index["n"] += 1
        run_dir = Path(run_root) / payload["report"]["run_name"]
        _write_fake_combo_run(run_dir, full_pass_rate=0.10 if call_index["n"] == 1 else 0.0)
        return run_dir

    monkeypatch.setattr("src.challenge.hyro_sweep.run_hyro_backtest_payload", _fake_run)
    output_dir = run_hyro_sweep(sweep_config)
    results = pd.read_csv(output_dir / "sweep_results.csv")
    assert len(results) == 4
    assert "full_two_step_pass_rate" in results.columns
    assert "rule_breach_rate" in results.columns
    assert "risk_per_trade_pct" in results.columns
    assert "donchian_n" in results.columns
