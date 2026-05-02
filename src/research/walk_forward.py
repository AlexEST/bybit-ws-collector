from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.backtest.engine import BacktestResult
from src.backtest.metrics import compute_metrics, metrics_frame
from src.backtest.run_backtest import execute_backtest_from_frames, run_backtest_from_frames
from src.features.indicators import TIMEFRAME_TO_DELTA
from src.reports.report import create_run_dir, save_equity_curve_plot
from src.research.common import apply_overrides, isoformat_or_none, iter_grid, load_base_data, slice_dataframe, to_builtin, to_utc_timestamp


TRADE_SCALE_COLUMNS = ["quantity", "gross_pnl", "net_pnl", "fees", "funding_pnl"]


def generate_walk_forward_windows(
    start: str | pd.Timestamp,
    end_exclusive: str | pd.Timestamp,
    *,
    train_months: int,
    test_months: int,
    anchored: bool,
) -> list[dict[str, pd.Timestamp]]:
    start_ts = to_utc_timestamp(start)
    end_ts = to_utc_timestamp(end_exclusive)
    if start_ts is None or end_ts is None:
        raise ValueError("Walk-forward start and end_exclusive must both be defined")
    cursor = start_ts
    windows: list[dict[str, pd.Timestamp]] = []

    while True:
        train_start = start_ts if anchored else cursor
        train_end = cursor + pd.DateOffset(months=train_months)
        test_start = train_end
        test_end = test_start + pd.DateOffset(months=test_months)
        if test_end > end_ts:
            break
        windows.append(
            {
                "train_start": train_start,
                "train_end": train_end,
                "test_start": test_start,
                "test_end": test_end,
            }
        )
        cursor = cursor + pd.DateOffset(months=test_months)

    return windows


def select_best_train_row(summary: pd.DataFrame, selection_metric: str) -> pd.Series:
    if selection_metric not in summary.columns:
        raise ValueError(f"Selection metric not found in train summary: {selection_metric}")
    filtered = summary.dropna(subset=[selection_metric])
    if filtered.empty:
        raise ValueError(f"Train summary has no finite values for metric: {selection_metric}")
    ascending = selection_metric in {"max_drawdown"}
    return filtered.sort_values(selection_metric, ascending=ascending).iloc[0]


def stitch_oos_results(
    results: list[tuple[str, BacktestResult]],
    *,
    initial_equity: float,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    scaled_curves: list[pd.DataFrame] = []
    scaled_trades: list[pd.DataFrame] = []
    portfolio_equity = initial_equity

    for window_id, result in results:
        curve = result.equity_curve.copy()
        if curve.empty:
            continue

        scale_factor = portfolio_equity / float(curve["equity"].iloc[0])
        curve["window_id"] = window_id
        curve["scale_factor"] = scale_factor
        curve["equity"] = curve["equity"] * scale_factor
        curve["cash"] = curve["cash"] * scale_factor
        curve["exposure_notional"] = curve["exposure_notional"] * scale_factor
        scaled_curves.append(curve)
        portfolio_equity = float(curve["equity"].iloc[-1])

        if not result.trades.empty:
            trades = result.trades.copy()
            trades["window_id"] = window_id
            trades["scale_factor"] = scale_factor
            for column in TRADE_SCALE_COLUMNS:
                if column in trades.columns:
                    trades[column] = trades[column] * scale_factor
            scaled_trades.append(trades)

    combined_curve = pd.concat(scaled_curves, ignore_index=True) if scaled_curves else pd.DataFrame()
    combined_trades = pd.concat(scaled_trades, ignore_index=True) if scaled_trades else pd.DataFrame()
    return combined_curve, combined_trades


def run_walk_forward(config_path: Path) -> Path:
    with config_path.open("r", encoding="utf-8") as handle:
        walk_forward_payload = yaml.safe_load(handle)

    base_config_path = Path(walk_forward_payload["base_config"])
    base_payload, bars, funding, mark_bars = load_base_data(base_config_path)
    timeframe = base_payload["timeframe"]
    timeframe_delta = TIMEFRAME_TO_DELTA[timeframe]

    wf_start = walk_forward_payload.get("start") or base_payload.get("start") or bars["open_time"].iloc[0]
    wf_end_exclusive = walk_forward_payload.get("end")
    if wf_end_exclusive is None:
        wf_end_exclusive = bars["open_time"].iloc[-1] + timeframe_delta

    windows = generate_walk_forward_windows(
        start=wf_start,
        end_exclusive=wf_end_exclusive,
        train_months=int(walk_forward_payload["train_months"]),
        test_months=int(walk_forward_payload["test_months"]),
        anchored=bool(walk_forward_payload.get("anchored", False)),
    )
    if not windows:
        raise ValueError("No walk-forward windows generated for the provided configuration")

    root = create_run_dir(walk_forward_payload.get("run_name", f"walk_forward_{config_path.stem}"), root="runs")
    grid = walk_forward_payload["grid"]
    selection_metric = walk_forward_payload.get("selection_metric", "sharpe")

    window_rows: list[dict[str, Any]] = []
    oos_results: list[tuple[str, BacktestResult]] = []

    for index, window in enumerate(windows, start=1):
        window_id = f"window_{index:03d}"
        train_bars = slice_dataframe(
            bars,
            time_column="open_time",
            start=window["train_start"],
            end=window["train_end"],
            end_inclusive=False,
        )
        train_funding = slice_dataframe(
            funding,
            time_column="funding_time",
            start=window["train_start"],
            end=window["train_end"],
            end_inclusive=False,
        )
        train_mark = None
        if mark_bars is not None:
            train_mark = slice_dataframe(
                mark_bars,
                time_column="open_time",
                start=window["train_start"],
                end=window["train_end"],
                end_inclusive=False,
            )
        test_bars = slice_dataframe(
            bars,
            time_column="open_time",
            start=window["test_start"],
            end=window["test_end"],
            end_inclusive=False,
        )
        test_funding = slice_dataframe(
            funding,
            time_column="funding_time",
            start=window["test_start"],
            end=window["test_end"],
            end_inclusive=False,
        )
        test_mark = None
        if mark_bars is not None:
            test_mark = slice_dataframe(
                mark_bars,
                time_column="open_time",
                start=window["test_start"],
                end=window["test_end"],
                end_inclusive=False,
            )
        if train_bars.empty or test_bars.empty:
            continue

        train_rows: list[dict[str, Any]] = []
        for overrides in iter_grid(grid):
            train_payload = apply_overrides(base_payload, overrides)
            train_payload["start"] = isoformat_or_none(window["train_start"])
            train_payload["end"] = isoformat_or_none(window["train_end"])
            _, train_result = run_backtest_from_frames(
                config_payload=train_payload,
                bars=train_bars,
                funding=train_funding,
                mark_bars=train_mark,
            )
            train_row: dict[str, Any] = {"window_id": window_id}
            train_row.update(overrides)
            train_row.update(train_result.metrics)
            train_rows.append(train_row)

        train_summary = metrics_frame(train_rows)
        train_summary.to_csv(root / f"{window_id}_train_grid.csv", index=False)
        best_train_row = select_best_train_row(train_summary, selection_metric)
        best_overrides = {key: to_builtin(best_train_row[key]) for key in grid.keys()}

        test_payload = apply_overrides(base_payload, best_overrides)
        test_payload["start"] = isoformat_or_none(window["test_start"])
        test_payload["end"] = isoformat_or_none(window["test_end"])
        test_payload["report"]["run_name"] = f"{walk_forward_payload.get('artifact_prefix', 'walk_forward')}_{window_id}_oos"
        test_result, run_dir = execute_backtest_from_frames(
            config_payload=test_payload,
            bars=test_bars,
            funding=test_funding,
            mark_bars=test_mark,
            run_root=str(root),
        )
        oos_results.append((window_id, test_result))

        row: dict[str, Any] = {
            "window_id": window_id,
            "run_dir": str(run_dir),
            "selection_metric": selection_metric,
            "train_start": isoformat_or_none(window["train_start"]),
            "train_end_exclusive": isoformat_or_none(window["train_end"]),
            "test_start": isoformat_or_none(window["test_start"]),
            "test_end_exclusive": isoformat_or_none(window["test_end"]),
            "train_bars": len(train_bars),
            "test_bars": len(test_bars),
        }
        for key in grid.keys():
            row[f"best_{key}"] = best_train_row[key]
        for column, value in best_train_row.items():
            if column == "window_id" or column in grid:
                continue
            row[f"train_{column}"] = value
        for metric_key, metric_value in test_result.metrics.items():
            row[f"test_{metric_key}"] = metric_value
        window_rows.append(row)

    window_summary = pd.DataFrame(window_rows)
    if window_summary.empty:
        raise ValueError("Walk-forward produced no completed windows")
    window_summary.to_csv(root / "windows.csv", index=False)

    combined_curve, combined_trades = stitch_oos_results(
        oos_results,
        initial_equity=float(base_payload["execution"]["initial_cash"]),
    )
    combined_curve.to_csv(root / "oos_equity_curve.csv", index=False)
    combined_trades.to_csv(root / "oos_trades.csv", index=False)
    save_equity_curve_plot(combined_curve, root / "oos_equity_curve.png", title="Walk-Forward OOS Equity Curve")

    aggregate_metrics = compute_metrics(
        equity_curve=combined_curve,
        trades=combined_trades,
        timeframe=timeframe,
    )
    aggregate_metrics["windows"] = float(len(window_summary))
    aggregate_metrics["positive_test_window_rate"] = float((window_summary["test_total_return"] > 0.0).mean())
    aggregate_metrics["mean_test_total_return"] = float(window_summary["test_total_return"].mean())
    aggregate_metrics["median_test_total_return"] = float(window_summary["test_total_return"].median())
    aggregate_metrics["mean_test_sharpe"] = float(window_summary["test_sharpe"].mean())
    aggregate_metrics["median_test_sharpe"] = float(window_summary["test_sharpe"].median())

    with (root / "oos_metrics.json").open("w", encoding="utf-8") as handle:
        json.dump(aggregate_metrics, handle, indent=2, sort_keys=True)

    with (root / "config.snapshot.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(walk_forward_payload, handle, sort_keys=False)

    return root / "windows.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run walk-forward validation")
    parser.add_argument("--config", default="configs/validation/btc_walk_forward.yaml")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    summary_path = run_walk_forward(Path(args.config))
    print(f"Walk-forward summary saved to {summary_path}")


if __name__ == "__main__":
    main()
