from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import yaml

from src.backtest.metrics import compute_metrics
from src.backtest.run_backtest import run_backtest_from_frames
from src.backtest.warmup import indicator_warmup
from src.data.storage import write_dataframe
from src.features.indicators import TIMEFRAME_TO_DELTA
from src.reports.common import MARK_PRICE_WARNING, write_markdown
from src.reports.report import create_run_dir, save_equity_curve_plot, save_run_artifacts
from src.research.common import load_base_data, slice_dataframe, to_utc_timestamp
from src.research.walk_forward import stitch_oos_results


def generate_fixed_test_windows(
    *,
    start: str | pd.Timestamp,
    end_exclusive: str | pd.Timestamp,
    test_months: int,
    step_months: int,
) -> list[dict[str, pd.Timestamp]]:
    start_ts = to_utc_timestamp(start)
    end_ts = to_utc_timestamp(end_exclusive)
    if start_ts is None or end_ts is None:
        raise ValueError("Fixed WFO start and end_exclusive must both be defined")

    windows: list[dict[str, pd.Timestamp]] = []
    cursor = start_ts
    while True:
        window_end = cursor + pd.DateOffset(months=test_months)
        if window_end > end_ts:
            break
        windows.append({"start": cursor, "end": window_end})
        cursor = cursor + pd.DateOffset(months=step_months)
    return windows


def non_overlapping_windows(windows: list[dict[str, pd.Timestamp]]) -> list[dict[str, pd.Timestamp]]:
    """Keep the first window and each later one that starts once the last kept one has ended.

    Whole windows are dropped rather than trimmed, so the trades still add up to the equity curve.
    """
    kept: list[dict[str, pd.Timestamp]] = []
    for window in windows:
        if not kept or window["start"] >= kept[-1]["end"]:
            kept.append(window)
    return kept


def create_fixed_compare_dir(output_name: str) -> Path:
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    root = Path("runs") / "walk_forward" / f"{output_name}_{timestamp}"
    root.mkdir(parents=True, exist_ok=False)
    return root


def compute_drawdown(curve: pd.DataFrame) -> pd.DataFrame:
    if curve.empty:
        return pd.DataFrame(columns=["timestamp", "drawdown"])
    result = curve[["timestamp", "equity"]].copy()
    result["running_max"] = result["equity"].cummax()
    result["drawdown"] = result["equity"] / result["running_max"] - 1.0
    return result[["timestamp", "drawdown"]]


def save_comparison_plots(baseline_curve: pd.DataFrame, defensive_curve: pd.DataFrame, plots_dir: Path) -> None:
    plots_dir.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(12, 6))
    plt.plot(baseline_curve["timestamp"], baseline_curve["equity"], label="Baseline")
    plt.plot(defensive_curve["timestamp"], defensive_curve["equity"], label="Defensive")
    plt.title("Baseline vs Defensive OOS Equity")
    plt.xlabel("Timestamp")
    plt.ylabel("Equity")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "baseline_vs_defensive_oos_equity.png", dpi=150)
    plt.close()

    baseline_drawdown = compute_drawdown(baseline_curve)
    defensive_drawdown = compute_drawdown(defensive_curve)
    plt.figure(figsize=(12, 6))
    plt.plot(baseline_drawdown["timestamp"], baseline_drawdown["drawdown"], label="Baseline")
    plt.plot(defensive_drawdown["timestamp"], defensive_drawdown["drawdown"], label="Defensive")
    plt.title("Baseline vs Defensive OOS Drawdown")
    plt.xlabel("Timestamp")
    plt.ylabel("Drawdown")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "baseline_vs_defensive_drawdown.png", dpi=150)
    plt.close()


def build_comparison_summary(windows: pd.DataFrame, baseline_metrics: dict[str, float], defensive_metrics: dict[str, float]) -> dict[str, Any]:
    defensive_wins = int((windows["winner"] == "defensive").sum())
    baseline_wins = int((windows["winner"] == "baseline").sum())
    ties = int((windows["winner"] == "tie").sum())
    return {
        "windows": int(len(windows)),
        "windows_in_oos_total": int(windows["in_oos_total"].sum()),
        "defensive_wins": defensive_wins,
        "baseline_wins": baseline_wins,
        "ties": ties,
        "defensive_win_rate": float(defensive_wins / len(windows)) if len(windows) else 0.0,
        "avg_delta_return": float(windows["delta_return"].mean()) if len(windows) else 0.0,
        "median_delta_return": float(windows["delta_return"].median()) if len(windows) else 0.0,
        "avg_delta_maxdd": float(windows["delta_maxdd"].mean()) if len(windows) else 0.0,
        "defensive_worse_than_baseline_count": int((windows["delta_return"] < 0.0).sum()),
        "defensive_worse_by_more_than_5pct_count": int((windows["delta_return"] < -0.05).sum()),
        "baseline_total_oos_return": float(baseline_metrics["total_return"]),
        "defensive_total_oos_return": float(defensive_metrics["total_return"]),
        "baseline_oos_sharpe": float(baseline_metrics["sharpe"]),
        "defensive_oos_sharpe": float(defensive_metrics["sharpe"]),
        "baseline_oos_maxdd": float(baseline_metrics["max_drawdown"]),
        "defensive_oos_maxdd": float(defensive_metrics["max_drawdown"]),
    }


def build_summary_lines(summary: dict[str, Any]) -> list[str]:
    stable = summary["defensive_win_rate"] >= 0.6 and summary["median_delta_return"] > 0.0
    lines = [
        "# Fixed Rolling WFO Comparison",
        "",
        f"- Defensive wins: `{summary['defensive_wins']}` of `{summary['windows']}` windows. Baseline wins: `{summary['baseline_wins']}`. Ties: `{summary['ties']}`.",
        f"- Total OOS return, Sharpe and max drawdown stitch the `{summary['windows_in_oos_total']}` windows that do not overlap, so each period counts once. Wins count every window.",
        f"- Defensive total OOS return: `{summary['defensive_total_oos_return']:.2%}` vs baseline `{summary['baseline_total_oos_return']:.2%}`.",
        f"- Defensive OOS Sharpe: `{summary['defensive_oos_sharpe']:.3f}` vs baseline `{summary['baseline_oos_sharpe']:.3f}`.",
        f"- Defensive OOS max drawdown: `{summary['defensive_oos_maxdd']:.2%}` vs baseline `{summary['baseline_oos_maxdd']:.2%}`.",
        (
            "The result looks stable across rolling windows rather than depending on one or two isolated windows."
            if stable
            else "The result looks uneven across rolling windows and may depend on a smaller subset of windows."
        ),
        "",
        "This comparison does not optimize any parameters. Each window is a fixed out-of-sample test of the frozen baseline and frozen defensive configs.",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def run_fixed_wfo_compare(config_path: Path) -> Path:
    with config_path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)

    baseline_config_path = Path(payload["baseline_config"])
    defensive_config_path = Path(payload["defensive_config"])
    baseline_payload, baseline_bars, baseline_funding, baseline_mark = load_base_data(baseline_config_path)
    defensive_payload, defensive_bars, defensive_funding, defensive_mark = load_base_data(defensive_config_path)

    timeframe = baseline_payload["timeframe"]
    timeframe_delta = TIMEFRAME_TO_DELTA[timeframe]
    walk_forward = payload["walk_forward"]
    start = walk_forward["start"]
    end_exclusive = walk_forward.get("end")
    if end_exclusive is None:
        end_exclusive = min(
            baseline_bars["open_time"].iloc[-1],
            defensive_bars["open_time"].iloc[-1],
        ) + timeframe_delta

    windows = generate_fixed_test_windows(
        start=start,
        end_exclusive=end_exclusive,
        test_months=int(walk_forward["test_months"]),
        step_months=int(walk_forward["step_months"]),
    )
    if not windows:
        raise ValueError("No fixed WFO windows generated for the provided configuration")

    oos_total_starts = {window["start"] for window in non_overlapping_windows(windows)}

    output_name = payload.get("report", {}).get("output_name", "btc_fixed_compare")
    root = create_fixed_compare_dir(output_name)
    warmup_delta = max(indicator_warmup(baseline_payload), indicator_warmup(defensive_payload))

    window_rows: list[dict[str, Any]] = []
    baseline_results = []
    defensive_results = []

    for index, window in enumerate(windows, start=1):
        window_id = f"window_{index:03d}"
        warmup_start = window["start"] - warmup_delta
        baseline_test_bars = slice_dataframe(
            baseline_bars,
            time_column="open_time",
            start=warmup_start,
            end=window["end"],
            end_inclusive=False,
        )
        baseline_test_funding = slice_dataframe(
            baseline_funding,
            time_column="funding_time",
            start=warmup_start,
            end=window["end"],
            end_inclusive=False,
        )
        baseline_test_mark = None
        if baseline_mark is not None:
            baseline_test_mark = slice_dataframe(
                baseline_mark,
                time_column="open_time",
                start=warmup_start,
                end=window["end"],
                end_inclusive=False,
            )
        defensive_test_bars = slice_dataframe(
            defensive_bars,
            time_column="open_time",
            start=warmup_start,
            end=window["end"],
            end_inclusive=False,
        )
        defensive_test_funding = slice_dataframe(
            defensive_funding,
            time_column="funding_time",
            start=warmup_start,
            end=window["end"],
            end_inclusive=False,
        )
        defensive_test_mark = None
        if defensive_mark is not None:
            defensive_test_mark = slice_dataframe(
                defensive_mark,
                time_column="open_time",
                start=warmup_start,
                end=window["end"],
                end_inclusive=False,
            )
        if baseline_test_bars.empty or defensive_test_bars.empty:
            continue

        baseline_run_payload = baseline_payload.copy()
        baseline_run_payload["report"] = dict(baseline_payload["report"])
        baseline_run_payload["report"]["run_name"] = f"{output_name}_{window_id}_baseline"
        baseline_run_payload["start"] = warmup_start.isoformat()
        baseline_run_payload["end"] = window["end"].isoformat()
        defensive_run_payload = defensive_payload.copy()
        defensive_run_payload["report"] = dict(defensive_payload["report"])
        defensive_run_payload["report"]["run_name"] = f"{output_name}_{window_id}_defensive"
        defensive_run_payload["start"] = warmup_start.isoformat()
        defensive_run_payload["end"] = window["end"].isoformat()

        baseline_config, baseline_result = run_backtest_from_frames(
            config_payload=baseline_run_payload,
            bars=baseline_test_bars,
            funding=baseline_test_funding,
            mark_bars=baseline_test_mark,
            start_trading_at=window["start"],
        )
        defensive_config, defensive_result = run_backtest_from_frames(
            config_payload=defensive_run_payload,
            bars=defensive_test_bars,
            funding=defensive_test_funding,
            mark_bars=defensive_test_mark,
            start_trading_at=window["start"],
        )
        baseline_run_dir = create_run_dir(baseline_config.report.run_name, root=str(root))
        defensive_run_dir = create_run_dir(defensive_config.report.run_name, root=str(root))
        save_run_artifacts(
            result=baseline_result,
            config=baseline_config,
            config_payload=baseline_run_payload,
            run_dir=baseline_run_dir,
        )
        save_run_artifacts(
            result=defensive_result,
            config=defensive_config,
            config_payload=defensive_run_payload,
            run_dir=defensive_run_dir,
        )
        if baseline_config.report.save_processed_dataset:
            write_dataframe(
                baseline_result.signals,
                Path(baseline_config.data.processed_dir) / f"{baseline_run_dir.name}_signals.csv",
            )
        if defensive_config.report.save_processed_dataset:
            write_dataframe(
                defensive_result.signals,
                Path(defensive_config.data.processed_dir) / f"{defensive_run_dir.name}_signals.csv",
            )
        baseline_results.append((window_id, baseline_result))
        defensive_results.append((window_id, defensive_result))

        baseline_return = float(baseline_result.metrics["total_return"])
        defensive_return = float(defensive_result.metrics["total_return"])
        if defensive_return > baseline_return:
            winner = "defensive"
        elif defensive_return < baseline_return:
            winner = "baseline"
        else:
            winner = "tie"
        window_rows.append(
            {
                "window_id": window_id,
                "start": window["start"].isoformat(),
                "end": window["end"].isoformat(),
                "in_oos_total": window["start"] in oos_total_starts,
                "baseline_return": baseline_return,
                "defensive_return": defensive_return,
                "delta_return": defensive_return - baseline_return,
                "baseline_maxdd": float(baseline_result.metrics["max_drawdown"]),
                "defensive_maxdd": float(defensive_result.metrics["max_drawdown"]),
                "delta_maxdd": float(defensive_result.metrics["max_drawdown"] - baseline_result.metrics["max_drawdown"]),
                "baseline_sharpe": float(baseline_result.metrics["sharpe"]),
                "defensive_sharpe": float(defensive_result.metrics["sharpe"]),
                "baseline_trades": float(baseline_result.metrics["trades"]),
                "defensive_trades": float(defensive_result.metrics["trades"]),
                "winner": winner,
                "baseline_run_dir": str(baseline_run_dir),
                "defensive_run_dir": str(defensive_run_dir),
            }
        )

    windows_df = pd.DataFrame(window_rows)
    if windows_df.empty:
        raise ValueError("Fixed WFO comparison produced no completed windows")
    windows_df.to_csv(root / "windows.csv", index=False)

    oos_total_ids = set(windows_df.loc[windows_df["in_oos_total"], "window_id"])
    baseline_curve, baseline_trades = stitch_oos_results(
        [(window_id, result) for window_id, result in baseline_results if window_id in oos_total_ids],
        initial_equity=float(baseline_payload["execution"]["initial_cash"]),
    )
    defensive_curve, defensive_trades = stitch_oos_results(
        [(window_id, result) for window_id, result in defensive_results if window_id in oos_total_ids],
        initial_equity=float(defensive_payload["execution"]["initial_cash"]),
    )
    baseline_curve.to_csv(root / "baseline_oos_equity.csv", index=False)
    defensive_curve.to_csv(root / "defensive_oos_equity.csv", index=False)
    baseline_trades.to_csv(root / "baseline_oos_trades.csv", index=False)
    defensive_trades.to_csv(root / "defensive_oos_trades.csv", index=False)

    save_equity_curve_plot(baseline_curve, root / "baseline_oos_equity.png", title="Baseline OOS Equity Curve")
    save_equity_curve_plot(defensive_curve, root / "defensive_oos_equity.png", title="Defensive OOS Equity Curve")
    save_comparison_plots(baseline_curve, defensive_curve, root / "plots")

    baseline_metrics = compute_metrics(baseline_curve, baseline_trades, timeframe)
    defensive_metrics = compute_metrics(defensive_curve, defensive_trades, timeframe)
    comparison_summary = build_comparison_summary(windows_df, baseline_metrics, defensive_metrics)
    with (root / "comparison_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(comparison_summary, handle, indent=2, sort_keys=True)
    write_markdown(root / "summary.md", build_summary_lines(comparison_summary))

    with (root / "config.snapshot.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(payload, handle, sort_keys=False)
    return root


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run fixed rolling OOS comparison for frozen baseline vs defensive configs")
    parser.add_argument("--config", default="configs/walk_forward/btc_fixed_strategy_compare.yaml")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_dir = run_fixed_wfo_compare(Path(args.config))
    print(f"Fixed WFO comparison saved to {run_dir}")


if __name__ == "__main__":
    main()
