from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import matplotlib
import pandas as pd
import pytest
import yaml

from src.backtest.engine import BacktestResult
from src.backtest.metrics import compute_metrics
from src.research.fixed_wfo_compare import generate_fixed_test_windows, non_overlapping_windows, run_fixed_wfo_compare
from tests.helpers_market import write_swinging_market, write_yaml

matplotlib.use("Agg")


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


@pytest.mark.parametrize(
    ("test_months", "step_months", "expected_start_months"),
    [(6, 3, [1, 7]), (6, 6, [1, 7]), (3, 2, [1, 5, 9]), (2, 4, [1, 5, 9])],
)
def test_non_overlapping_windows_start_after_the_last_kept_one_ends(
    test_months: int, step_months: int, expected_start_months: list[int]
) -> None:
    windows = generate_fixed_test_windows(
        start="2020-01-01", end_exclusive="2021-01-01", test_months=test_months, step_months=step_months
    )

    kept = non_overlapping_windows(windows)

    assert [window["start"].month for window in kept] == expected_start_months


def test_overlapping_windows_count_each_period_once_in_the_totals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    market_config = write_swinging_market(tmp_path) | {"start": "2023-01-01"}
    write_yaml("baseline.yaml", market_config)
    write_yaml("defensive.yaml", market_config | {"strategy": market_config["strategy"] | {"atr_multiplier": 3.0}})
    comparison = {
        "baseline_config": "baseline.yaml",
        "defensive_config": "defensive.yaml",
        "walk_forward": {"start": "2023-03-01", "end": "2023-08-01", "test_months": 2, "step_months": 1},
    }

    run_dir = run_fixed_wfo_compare(write_yaml("compare.yaml", comparison))

    windows = pd.read_csv(run_dir / "windows.csv")
    totals = json.loads((run_dir / "comparison_summary.json").read_text(encoding="utf-8"))
    assert windows["start"].str[:7].tolist() == ["2023-03", "2023-04", "2023-05", "2023-06"]
    assert windows["in_oos_total"].tolist() == [True, False, True, False]
    assert (totals["windows"], totals["windows_in_oos_total"]) == (4, 2)
    for side in ("baseline", "defensive"):
        curve = pd.read_csv(run_dir / f"{side}_oos_equity.csv", parse_dates=["timestamp"])
        trades = pd.read_csv(run_dir / f"{side}_oos_trades.csv")
        march_and_may = windows.loc[[0, 2], f"{side}_return"]
        assert len(trades) > 0
        assert curve["timestamp"].is_unique
        assert len(curve) == 6 * (31 + 30 + 31 + 30)
        assert totals[f"{side}_total_oos_return"] == pytest.approx((1 + march_and_may).prod() - 1)
        assert totals[f"{side}_total_oos_return"] == pytest.approx(trades["net_pnl"].sum() / 1000.0)
