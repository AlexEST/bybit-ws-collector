from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.reports.strategy_reconcile import build_reconciliation, run_strategy_reconcile


def _write_run(run_dir: Path, trades: pd.DataFrame, equity_curve: pd.DataFrame, metrics: dict[str, float]) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    trades.to_csv(run_dir / "trades.csv", index=False)
    equity_curve.to_csv(run_dir / "equity_curve.csv", index=False)
    with (run_dir / "metrics.json").open("w", encoding="utf-8") as handle:
        json.dump(metrics, handle)


def _sample_trades() -> tuple[pd.DataFrame, pd.DataFrame]:
    baseline = pd.DataFrame(
        {
            "trade_id": [1, 2],
            "side": ["long", "long"],
            "entry_time": pd.to_datetime(["2024-01-01 00:00:00+00:00", "2024-01-02 00:00:00+00:00"]),
            "exit_time": pd.to_datetime(["2024-01-01 08:00:00+00:00", "2024-01-02 08:00:00+00:00"]),
            "entry_price": [100.0, 100.0],
            "exit_price": [101.0, 99.0],
            "quantity": [1.0, 1.0],
            "gross_pnl": [10.0, -5.0],
            "net_pnl": [10.0, -5.0],
            "fees": [0.0, 0.0],
            "funding_pnl": [0.0, 0.0],
            "return_pct": [0.01, -0.01],
            "bars_held": [2, 2],
            "exit_reason": ["atr_stop", "atr_stop"],
            "entry_notional": [1000.0, 1000.0],
        }
    )
    defensive = pd.DataFrame(
        {
            "trade_id": [10, 11],
            "side": ["long", "long"],
            "entry_time": pd.to_datetime(["2024-01-01 00:00:00+00:00", "2024-01-03 00:00:00+00:00"]),
            "exit_time": pd.to_datetime(["2024-01-01 08:00:00+00:00", "2024-01-03 08:00:00+00:00"]),
            "entry_price": [100.0, 100.0],
            "exit_price": [100.9, 101.0],
            "quantity": [1.0, 1.0],
            "gross_pnl": [8.0, 4.0],
            "net_pnl": [8.0, 4.0],
            "fees": [0.0, 0.0],
            "funding_pnl": [0.0, 0.0],
            "return_pct": [0.008, 0.01],
            "bars_held": [2, 2],
            "exit_reason": ["atr_stop", "atr_stop"],
            "entry_notional": [900.0, 1000.0],
        }
    )
    return baseline, defensive


def _sample_equity(final_value: float) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2024-01-01 00:00:00+00:00", "2024-01-04 00:00:00+00:00"]),
            "equity": [100000.0, final_value],
            "cash": [100000.0, final_value],
            "exposure_notional": [0.0, 0.0],
        }
    )


def test_reconciliation_handles_unmatched_trades(tmp_path: Path) -> None:
    baseline_trades, defensive_trades = _sample_trades()
    baseline_dir = tmp_path / "baseline"
    defensive_dir = tmp_path / "defensive"
    _write_run(
        baseline_dir,
        baseline_trades,
        _sample_equity(100005.0),
        {"initial_equity": 100000.0, "final_equity": 100005.0, "fees_total": 0.0, "funding_total": 0.0, "avg_exposure": 0.2},
    )
    _write_run(
        defensive_dir,
        defensive_trades,
        _sample_equity(100012.0),
        {"initial_equity": 100000.0, "final_equity": 100012.0, "fees_total": 0.0, "funding_total": 0.0, "avg_exposure": 0.25},
    )

    output_dir = tmp_path / "reconcile"
    run_strategy_reconcile(
        baseline_run=baseline_dir,
        defensive_run=defensive_dir,
        entry_tolerance_bars=1,
        output_dir=output_dir,
    )

    assert (output_dir / "reconciliation.csv").exists()
    assert (output_dir / "reconciliation_summary.json").exists()
    assert (output_dir / "summary.md").exists()


def test_reconciliation_matched_delta_matches_trade_compare_sum(tmp_path: Path) -> None:
    baseline_trades, defensive_trades = _sample_trades()
    baseline_dir = tmp_path / "baseline"
    defensive_dir = tmp_path / "defensive"
    _write_run(
        baseline_dir,
        baseline_trades,
        _sample_equity(100005.0),
        {"initial_equity": 100000.0, "final_equity": 100005.0, "fees_total": 0.0, "funding_total": 0.0, "avg_exposure": 0.2},
    )
    _write_run(
        defensive_dir,
        defensive_trades,
        _sample_equity(100012.0),
        {"initial_equity": 100000.0, "final_equity": 100012.0, "fees_total": 0.0, "funding_total": 0.0, "avg_exposure": 0.25},
    )

    _, summary, comparison = build_reconciliation(
        baseline_run=baseline_dir,
        defensive_run=defensive_dir,
        entry_tolerance_bars=1,
    )

    assert summary["matched_trade_delta_pnl"] == float(comparison["delta_net_pnl"].sum())
