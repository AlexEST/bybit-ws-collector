from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.reports.stop_trigger_diff import run_stop_trigger_diff


def _write_trades(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, index=False)


def test_stop_trigger_diff_handles_unmatched_trades(tmp_path: Path) -> None:
    last_run = tmp_path / "last"
    mark_run = tmp_path / "mark"
    _write_trades(
        last_run / "trades.csv",
        [
            {
                "trade_id": 1,
                "side": "long",
                "entry_time": "2024-01-01 00:00:00+00:00",
                "exit_time": "2024-01-01 08:00:00+00:00",
                "entry_price": 100.0,
                "exit_price": 99.0,
                "quantity": 1.0,
                "gross_pnl": -1.0,
                "net_pnl": -1.0,
                "fees": 0.0,
                "funding_pnl": 0.0,
                "return_pct": -0.01,
                "bars_held": 2,
                "exit_reason": "atr_stop",
                "symbol": "BTCUSDT",
            },
            {
                "trade_id": 2,
                "side": "long",
                "entry_time": "2024-01-02 00:00:00+00:00",
                "exit_time": "2024-01-02 08:00:00+00:00",
                "entry_price": 100.0,
                "exit_price": 102.0,
                "quantity": 1.0,
                "gross_pnl": 2.0,
                "net_pnl": 2.0,
                "fees": 0.0,
                "funding_pnl": 0.0,
                "return_pct": 0.02,
                "bars_held": 2,
                "exit_reason": "end_of_test",
                "symbol": "BTCUSDT",
            },
        ],
    )
    _write_trades(
        mark_run / "trades.csv",
        [
            {
                "trade_id": 10,
                "side": "long",
                "entry_time": "2024-01-01 00:00:00+00:00",
                "exit_time": "2024-01-01 04:00:00+00:00",
                "entry_price": 100.0,
                "exit_price": 98.5,
                "quantity": 1.0,
                "gross_pnl": -1.5,
                "net_pnl": -1.5,
                "fees": 0.0,
                "funding_pnl": 0.0,
                "return_pct": -0.015,
                "bars_held": 1,
                "exit_reason": "atr_stop",
                "symbol": "BTCUSDT",
            }
        ],
    )

    output_dir = tmp_path / "diff"
    run_stop_trigger_diff(last_run=last_run, mark_run=mark_run, output_dir=output_dir)

    assert (output_dir / "stop_trigger_diff.csv").exists()
    summary = pd.read_json(output_dir / "stop_trigger_diff_summary.json", typ="series")
    assert int(summary["matched_trades"]) == 1
    assert int(summary["unmatched_last_trades"]) == 1
