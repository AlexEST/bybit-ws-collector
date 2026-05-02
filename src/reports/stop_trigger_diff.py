from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.attribution import load_trades
from src.reports.common import MARK_PRICE_WARNING, load_timeframe_delta, write_markdown
from src.reports.trade_compare import enrich_trade_fields, match_trades


def _build_diff_frame(last_trades: pd.DataFrame, mark_trades: pd.DataFrame, tolerance: pd.Timedelta) -> tuple[pd.DataFrame, dict[str, Any]]:
    comparison, summary = match_trades(
        baseline_trades=last_trades,
        defensive_trades=mark_trades,
        entry_tolerance=tolerance,
    )
    if comparison.empty:
        empty = pd.DataFrame(
            columns=[
                "trade_id",
                "side",
                "entry_time",
                "last_exit_time",
                "mark_exit_time",
                "last_exit_reason",
                "mark_exit_reason",
                "last_exit_price",
                "mark_exit_price",
                "last_net_pnl",
                "mark_net_pnl",
                "delta_pnl",
                "mark_stopped_earlier",
                "mark_stopped_later",
            ]
        )
        return empty, {
            "matched_trades": 0,
            "unmatched_last_trades": summary["unmatched_baseline_trades"],
            "unmatched_mark_trades": summary["unmatched_defensive_trades"],
            "mark_stopped_earlier_count": 0,
            "mark_stopped_later_count": 0,
            "total_delta_pnl": 0.0,
            "median_delta_pnl": 0.0,
            "worst_delta_pnl": 0.0,
        }

    frame = pd.DataFrame(
        {
            "trade_id": comparison["baseline_trade_id"],
            "mark_trade_id": comparison["defensive_trade_id"],
            "side": comparison["side"],
            "entry_time": comparison["entry_time_baseline"],
            "last_exit_time": comparison["exit_time_baseline"],
            "mark_exit_time": comparison["exit_time_defensive"],
            "last_exit_reason": comparison["baseline_exit_reason"],
            "mark_exit_reason": comparison["defensive_exit_reason"],
            "last_exit_price": comparison["baseline_exit_price"],
            "mark_exit_price": comparison["defensive_exit_price"],
            "last_net_pnl": comparison["baseline_net_pnl"],
            "mark_net_pnl": comparison["defensive_net_pnl"],
            "delta_pnl": comparison["delta_net_pnl"],
            "bars_held_last": comparison.get("baseline_bars_held"),
            "bars_held_mark": comparison.get("defensive_bars_held"),
        }
    )
    frame["last_exit_time"] = pd.to_datetime(frame["last_exit_time"], utc=True, format="mixed")
    frame["mark_exit_time"] = pd.to_datetime(frame["mark_exit_time"], utc=True, format="mixed")
    frame["mark_stopped_earlier"] = (
        frame["last_exit_reason"].fillna("").str.contains("stop", case=False)
        & frame["mark_exit_reason"].fillna("").str.contains("stop", case=False)
        & (frame["mark_exit_time"] < frame["last_exit_time"])
    )
    frame["mark_stopped_later"] = (
        frame["last_exit_reason"].fillna("").str.contains("stop", case=False)
        & frame["mark_exit_reason"].fillna("").str.contains("stop", case=False)
        & (frame["mark_exit_time"] > frame["last_exit_time"])
    )
    summary_payload = {
        "matched_trades": int(len(frame)),
        "unmatched_last_trades": int(summary["unmatched_baseline_trades"]),
        "unmatched_mark_trades": int(summary["unmatched_defensive_trades"]),
        "mark_stopped_earlier_count": int(frame["mark_stopped_earlier"].sum()),
        "mark_stopped_later_count": int(frame["mark_stopped_later"].sum()),
        "total_delta_pnl": float(frame["delta_pnl"].sum()),
        "median_delta_pnl": float(frame["delta_pnl"].median()),
        "worst_delta_pnl": float(frame["delta_pnl"].min()),
    }
    return frame, summary_payload


def _summary_lines(summary: dict[str, Any]) -> list[str]:
    lines = [
        "# Stop Trigger Diff",
        "",
        f"- Matched trades: `{summary['matched_trades']}`",
        f"- Unmatched last-replay trades: `{summary['unmatched_last_trades']}`",
        f"- Unmatched mark-replay trades: `{summary['unmatched_mark_trades']}`",
        f"- Mark stopped earlier: `{summary['mark_stopped_earlier_count']}`",
        f"- Mark stopped later: `{summary['mark_stopped_later_count']}`",
        f"- Total delta PnL (mark - last): `{summary['total_delta_pnl']:.2f}`",
        f"- Median delta PnL: `{summary['median_delta_pnl']:.2f}`",
        f"- Worst delta PnL: `{summary['worst_delta_pnl']:.2f}`",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def default_output_dir(last_run: Path, mark_run: Path) -> Path:
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    return Path("runs") / f"stop_trigger_diff_{last_run.name}_vs_{mark_run.name}_{timestamp}"


def run_stop_trigger_diff(
    *,
    last_run: Path,
    mark_run: Path,
    output_dir: Path | None = None,
    entry_tolerance_bars: int = 1,
) -> Path:
    last_trades = enrich_trade_fields(load_trades(last_run / "trades.csv"), last_run)
    mark_trades = enrich_trade_fields(load_trades(mark_run / "trades.csv"), mark_run)
    tolerance = max(load_timeframe_delta(last_run), load_timeframe_delta(mark_run)) * int(entry_tolerance_bars)
    diff_frame, summary = _build_diff_frame(last_trades, mark_trades, tolerance)
    if not diff_frame.empty:
        diff_frame["last_run_dir"] = str(last_run)
        diff_frame["mark_run_dir"] = str(mark_run)

    destination = output_dir or default_output_dir(last_run, mark_run)
    destination.mkdir(parents=True, exist_ok=False)
    diff_frame.to_csv(destination / "stop_trigger_diff.csv", index=False)
    with (destination / "stop_trigger_diff_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(destination / "summary.md", _summary_lines(summary))
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compare stop exit behavior between last-price and mark-stop replay runs")
    parser.add_argument("--last-run", required=True)
    parser.add_argument("--mark-run", required=True)
    parser.add_argument("--entry-tolerance-bars", type=int, default=1)
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    destination = run_stop_trigger_diff(
        last_run=Path(args.last_run),
        mark_run=Path(args.mark_run),
        output_dir=output_dir,
        entry_tolerance_bars=args.entry_tolerance_bars,
    )
    print(f"Stop trigger diff artifacts saved to {destination}")


if __name__ == "__main__":
    main()
