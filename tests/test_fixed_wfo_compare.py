from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import yaml

from src.backtest.engine import BacktestResult
from src.backtest.metrics import compute_metrics
from src.research.fixed_wfo_compare import generate_fixed_test_windows, run_fixed_wfo_compare


def test_generate_fixed_test_windows() -> None:
    windows = generate_fixed_test_windows(
        start="2020-01-01 00:00:00+00:00",
        end_exclusive="2020-10-01 00:00:00+00:00",
        test_months=3,
        step_months=2,
    )

    assert len(windows) == 4
    assert windows[0]["start"] == pd.Timestamp("2020-01-01 00:00:00+00:00")
    assert windows[0]["end"] == pd.Timestamp("2020-04-01 00:00:00+00:00")
    assert windows[1]["start"] == pd.Timestamp("2020-03-01 00:00:00+00:00")


def test_fixed_wfo_compare_uses_fixed_configs_without_optimization(tmp_path, monkeypatch) -> None:
    module = __import__("src.research.fixed_wfo_compare", fromlist=["dummy"])

    config_path = tmp_path / "fixed_compare.yaml"
    config_path.write_text(
        yaml.safe_dump(
            {
                "baseline_config": "baseline.yaml",
                "defensive_config": "defensive.yaml",
                "walk_forward": {
                    "start": "2020-01-01",
                    "end": "2020-10-01",
                    "test_months": 3,
                    "step_months": 3,
                },
                "report": {"output_name": "test_fixed_compare"},
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    bars = pd.DataFrame(
        {
            "open_time": pd.to_datetime(
                [
                    "2020-01-01 00:00:00+00:00",
                    "2020-02-01 00:00:00+00:00",
                    "2020-03-01 00:00:00+00:00",
                    "2020-04-01 00:00:00+00:00",
                    "2020-05-01 00:00:00+00:00",
                    "2020-06-01 00:00:00+00:00",
                    "2020-07-01 00:00:00+00:00",
                    "2020-08-01 00:00:00+00:00",
                    "2020-09-01 00:00:00+00:00",
                ]
            )
        }
    )
    funding = pd.DataFrame({"funding_time": pd.to_datetime(["2020-01-01 00:00:00+00:00"]), "symbol": ["BTCUSDT"]})
    baseline_payload = {
        "symbol": "BTCUSDT",
        "timeframe": "4h",
        "execution": {"initial_cash": 100.0},
        "strategy": {"donchian_window": 55, "atr_window": 20, "regime_ma_window": 10, "regime_timeframe": "1d"},
        "data": {"processed_dir": str(tmp_path)},
        "report": {"run_name": "baseline", "save_processed_dataset": False},
    }
    defensive_payload = {
        "symbol": "BTCUSDT",
        "timeframe": "4h",
        "execution": {"initial_cash": 100.0},
        "strategy": {"donchian_window": 55, "atr_window": 20, "regime_ma_window": 10, "regime_timeframe": "1d"},
        "data": {"processed_dir": str(tmp_path)},
        "risk": {"breakeven_enabled": True},
        "report": {"run_name": "defensive", "save_processed_dataset": False},
    }

    def fake_load_base_data(path: Path):
        if str(path) == "baseline.yaml":
            return baseline_payload.copy(), bars.copy(), funding.copy(), None
        return defensive_payload.copy(), bars.copy(), funding.copy(), None

    calls: list[tuple[str, dict[str, object]]] = []

    def fake_run_backtest_from_frames(config_payload, bars, funding, mark_bars=None, start_trading_at=None):
        calls.append((config_payload["report"]["run_name"], config_payload))
        start = pd.Timestamp(start_trading_at)
        end = pd.Timestamp(config_payload["end"])
        equity_end = 110.0 if "baseline" in config_payload["report"]["run_name"] else 120.0
        curve = pd.DataFrame(
            {
                "timestamp": [start, end - pd.Timedelta(hours=4)],
                "equity": [100.0, equity_end],
                "cash": [100.0, equity_end],
                "exposure_notional": [0.0, 0.0],
            }
        )
        trades = pd.DataFrame(
            {
                "net_pnl": [equity_end - 100.0],
                "return_pct": [(equity_end / 100.0) - 1.0],
                "quantity": [1.0],
                "gross_pnl": [equity_end - 100.0],
                "fees": [0.0],
                "funding_pnl": [0.0],
            }
        )
        result = BacktestResult(
            signals=pd.DataFrame(),
            equity_curve=curve,
            trades=trades,
            funding_ledger=pd.DataFrame(),
            metrics=compute_metrics(curve, trades, "4h"),
        )
        config = SimpleNamespace(
            report=SimpleNamespace(
                run_name=config_payload["report"]["run_name"],
                save_processed_dataset=False,
            ),
            data=SimpleNamespace(processed_dir=str(tmp_path)),
        )
        return config, result

    output_dir = tmp_path / "walk_forward_run"

    monkeypatch.setattr(module, "load_base_data", fake_load_base_data)
    monkeypatch.setattr(module, "run_backtest_from_frames", fake_run_backtest_from_frames)
    monkeypatch.setattr(module, "create_fixed_compare_dir", lambda output_name: output_dir)
    monkeypatch.setattr(module, "create_run_dir", lambda run_name, root="runs": Path(root) / run_name)
    monkeypatch.setattr(module, "save_run_artifacts", lambda result, config, config_payload, run_dir: run_dir.mkdir(parents=True, exist_ok=True))
    monkeypatch.setattr(module, "write_dataframe", lambda df, path: path)

    run_dir = run_fixed_wfo_compare(config_path)

    assert run_dir == output_dir
    assert len(calls) == 6
    baseline_calls = [payload for name, payload in calls if "baseline" in name]
    defensive_calls = [payload for name, payload in calls if "defensive" in name]
    assert all(call["strategy"]["donchian_window"] == 55 for call in baseline_calls)
    assert all(call["strategy"]["donchian_window"] == 55 for call in defensive_calls)
    assert all("risk" not in call or call["risk"].get("breakeven_enabled") is not True for call in baseline_calls)
    assert all(call["risk"]["breakeven_enabled"] is True for call in defensive_calls)
