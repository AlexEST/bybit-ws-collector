from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
import pandas as pd
import pytest

from src.backtest.run_backtest import execute_backtest
from src.research.validation import run_validation
from src.research.walk_forward import run_walk_forward
from tests.helpers_market import HISTORY_START, REGIME_MA_DAYS, write_swinging_market, write_yaml

matplotlib.use("Agg")

LATE_START = pd.Timestamp("2023-05-01", tz="UTC")


@pytest.fixture
def late_start_config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    monkeypatch.chdir(tmp_path)
    return write_swinging_market(tmp_path)


def _read_run(run_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    curve = pd.read_csv(run_dir / "equity_curve.csv", parse_dates=["timestamp"])
    trades = pd.read_csv(run_dir / "trades.csv", parse_dates=["entry_time"])
    return curve, trades


def test_late_start_trades_while_a_cold_moving_average_would_still_be_warming_up(late_start_config: dict[str, Any]) -> None:
    outcome, run_dir = execute_backtest(late_start_config)
    curve, trades = _read_run(run_dir)

    assert curve["timestamp"].iloc[0] == LATE_START
    assert trades["entry_time"].min() >= LATE_START
    assert trades["entry_time"].min() < LATE_START + pd.Timedelta(days=REGIME_MA_DAYS)
    assert outcome.signals["regime_ma"].notna().all()
    assert outcome.metrics["bars"] == len(curve)


def test_metrics_cover_only_the_trading_window(late_start_config: dict[str, Any]) -> None:
    outcome, _ = execute_backtest(late_start_config)
    window_years = (outcome.equity_curve["timestamp"].iloc[-1] - LATE_START) / pd.Timedelta(days=365.25)

    expected_cagr = (1 + outcome.metrics["total_return"]) ** (1 / window_years) - 1

    assert outcome.metrics["cagr"] == pytest.approx(expected_cagr, rel=1e-6)
    assert outcome.metrics["effective_start"] == LATE_START.isoformat()


def test_total_return_equals_net_pnl_when_the_first_bar_trades(late_start_config: dict[str, Any]) -> None:
    signals = execute_backtest(late_start_config)[0].signals
    first_entry = signals.loc[signals["trade_action"].str.startswith("enter"), "open_time"].iloc[0]
    late_start_config["start"] = first_entry.isoformat()

    outcome, _ = execute_backtest(late_start_config, run_root="runs/from_first_entry")

    assert outcome.trades["entry_time"].iloc[0] == first_entry
    assert outcome.metrics["total_return"] == pytest.approx(outcome.trades["net_pnl"].sum() / 1000.0)


def test_start_without_earlier_history_keeps_the_whole_curve(late_start_config: dict[str, Any]) -> None:
    late_start_config["start"] = "2022-12-01"
    outcome, _ = execute_backtest(late_start_config)

    assert outcome.equity_curve["timestamp"].iloc[0] == HISTORY_START


def test_validation_period_is_warm_from_its_first_bar(late_start_config: dict[str, Any]) -> None:
    write_yaml("base.yaml", late_start_config | {"start": "2023-01-01"})
    validation = {"configs": {"base": {"path": "base.yaml"}}, "periods": {"late": {"start": "2023-05-01", "end": "2023-06-05"}}}

    summary = pd.read_csv(run_validation(write_yaml("validation.yaml", validation)))
    curve, trades = _read_run(Path(summary["run_dir"].iloc[0]))

    assert curve["timestamp"].iloc[0] == LATE_START
    assert len(trades) > 0


def test_walk_forward_trades_in_test_windows_shorter_than_the_moving_average(late_start_config: dict[str, Any]) -> None:
    write_yaml("base.yaml", late_start_config | {"start": "2023-01-01"})
    walk_forward = {
        "base_config": "base.yaml",
        "start": "2023-03-01",
        "train_months": 2,
        "test_months": 1,
        "grid": {"strategy.donchian_window": [10, 15], "strategy.regime_ma_window": [REGIME_MA_DAYS]},
    }

    windows_path = run_walk_forward(write_yaml("walk_forward.yaml", walk_forward))
    windows = pd.read_csv(windows_path, parse_dates=["test_start", "test_end_exclusive"])
    oos_curve = pd.read_csv(windows_path.parent / "oos_equity_curve.csv", parse_dates=["timestamp"])

    assert len(windows) >= 3
    assert (windows["test_trades"] > 0).all()
    assert oos_curve["timestamp"].is_monotonic_increasing and oos_curve["timestamp"].is_unique
    assert oos_curve["timestamp"].iloc[0] == windows["test_start"].iloc[0]
    assert windows["test_bars"].sum() == len(oos_curve)
