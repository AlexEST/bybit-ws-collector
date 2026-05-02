from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.common import MARK_PRICE_WARNING, write_markdown


def _load_signals(run_dir: str | None) -> pd.DataFrame:
    if not run_dir:
        return pd.DataFrame()
    path = Path(run_dir) / "signals.csv"
    if not path.exists():
        return pd.DataFrame()
    signals = pd.read_csv(path)
    if signals.empty:
        return signals
    signals["open_time"] = pd.to_datetime(signals["open_time"], utc=True, format="mixed")
    for column in ("close", "high", "low", "mark_close", "mark_high", "mark_low"):
        if column in signals.columns:
            signals[column] = pd.to_numeric(signals[column], errors="coerce")
    if "mark_price_fallback" in signals.columns:
        signals["mark_price_fallback"] = signals["mark_price_fallback"].fillna(False).astype(bool)
    return signals


def _trade_window_metrics(signals: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> tuple[bool | None, int | None, float | None, float | None]:
    if signals.empty:
        return None, None, None, None
    window = signals[(signals["open_time"] >= start) & (signals["open_time"] <= end)].copy()
    if window.empty:
        return None, None, None, None
    fallback_count: int | None = None
    had_fallback: bool | None = None
    if "mark_price_fallback" in window.columns:
        fallback_count = int(window["mark_price_fallback"].sum())
        had_fallback = fallback_count > 0

    max_close_diff_pct = None
    if {"close", "mark_close"}.issubset(window.columns):
        denominator = window["mark_close"].replace(0.0, pd.NA)
        close_diff = ((window["close"] - window["mark_close"]).abs() / denominator) * 100.0
        if close_diff.notna().any():
            max_close_diff_pct = float(close_diff.max())

    max_high_low_diff_pct = None
    if {"high", "mark_high", "low", "mark_low"}.issubset(window.columns):
        high_den = window["mark_high"].replace(0.0, pd.NA)
        low_den = window["mark_low"].replace(0.0, pd.NA)
        high_diff = ((window["high"] - window["mark_high"]).abs() / high_den) * 100.0
        low_diff = ((window["low"] - window["mark_low"]).abs() / low_den) * 100.0
        combined = pd.concat([high_diff, low_diff], axis=1).max(axis=1)
        if combined.notna().any():
            max_high_low_diff_pct = float(combined.max())
    return had_fallback, fallback_count, max_close_diff_pct, max_high_low_diff_pct


def build_top_delta_trade_audit(stop_diff: pd.DataFrame, top: int) -> tuple[pd.DataFrame, dict[str, Any]]:
    if stop_diff.empty:
        empty = pd.DataFrame(
            columns=[
                "trade_id",
                "side",
                "entry_time",
                "last_exit_time",
                "mark_exit_time",
                "last_net_pnl",
                "mark_net_pnl",
                "delta_pnl",
                "last_exit_reason",
                "mark_exit_reason",
                "bars_held_last",
                "bars_held_mark",
                "had_fallback_bars",
                "fallback_bars_count",
                "max_close_diff_pct_during_trade",
                "max_high_low_diff_pct_during_trade",
                "audit_bucket",
            ]
        )
        return empty, {
            "trades": 0,
            "total_delta_pnl": 0.0,
            "top_positive_delta_pnl": 0.0,
            "top_negative_delta_pnl": 0.0,
            "improvement_driven_by_tail": False,
            "top_positive_trades_with_fallback": 0,
            "top_negative_trades_with_fallback": 0,
        }

    required_columns = {"trade_id", "entry_time", "last_exit_time", "mark_exit_time", "delta_pnl"}
    missing = required_columns - set(stop_diff.columns)
    if missing:
        raise ValueError(f"stop diff is missing required columns: {sorted(missing)}")

    working = stop_diff.copy()
    for column in ("entry_time", "last_exit_time", "mark_exit_time"):
        working[column] = pd.to_datetime(working[column], utc=True, format="mixed")
    for column in ("delta_pnl", "last_net_pnl", "mark_net_pnl"):
        if column in working.columns:
            working[column] = pd.to_numeric(working[column], errors="coerce")

    top_positive = working.sort_values("delta_pnl", ascending=False).head(top).copy()
    top_positive["audit_bucket"] = "top_positive"
    top_negative = working.sort_values("delta_pnl", ascending=True).head(top).copy()
    top_negative["audit_bucket"] = "top_negative"
    audit = pd.concat([top_positive, top_negative], ignore_index=True)

    mark_run_dir = str(audit["mark_run_dir"].dropna().iloc[0]) if "mark_run_dir" in audit.columns and audit["mark_run_dir"].notna().any() else None
    mark_signals = _load_signals(mark_run_dir)

    rows: list[dict[str, Any]] = []
    for row in audit.to_dict("records"):
        start = pd.Timestamp(row["entry_time"])
        end = max(pd.Timestamp(row["last_exit_time"]), pd.Timestamp(row["mark_exit_time"]))
        had_fallback, fallback_count, max_close_diff, max_hl_diff = _trade_window_metrics(mark_signals, start, end)
        rows.append(
            {
                "trade_id": row.get("trade_id"),
                "side": row.get("side"),
                "entry_time": row.get("entry_time"),
                "last_exit_time": row.get("last_exit_time"),
                "mark_exit_time": row.get("mark_exit_time"),
                "last_net_pnl": row.get("last_net_pnl"),
                "mark_net_pnl": row.get("mark_net_pnl"),
                "delta_pnl": row.get("delta_pnl"),
                "last_exit_reason": row.get("last_exit_reason"),
                "mark_exit_reason": row.get("mark_exit_reason"),
                "bars_held_last": row.get("bars_held_last"),
                "bars_held_mark": row.get("bars_held_mark"),
                "had_fallback_bars": had_fallback,
                "fallback_bars_count": fallback_count,
                "max_close_diff_pct_during_trade": max_close_diff,
                "max_high_low_diff_pct_during_trade": max_hl_diff,
                "audit_bucket": row.get("audit_bucket"),
            }
        )
    report = pd.DataFrame(rows)

    total_delta = float(working["delta_pnl"].sum())
    positive_contrib = float(top_positive["delta_pnl"].sum())
    negative_contrib = float(top_negative["delta_pnl"].sum())
    improvement_tail = False
    if total_delta > 0.0:
        improvement_tail = positive_contrib / total_delta > 0.7
    summary = {
        "trades": int(len(working)),
        "total_delta_pnl": total_delta,
        "top_positive_delta_pnl": positive_contrib,
        "top_negative_delta_pnl": negative_contrib,
        "improvement_driven_by_tail": improvement_tail,
        "top_positive_trades_with_fallback": int(
            report[(report["audit_bucket"] == "top_positive") & (report["had_fallback_bars"] == True)].shape[0]
        ),
        "top_negative_trades_with_fallback": int(
            report[(report["audit_bucket"] == "top_negative") & (report["had_fallback_bars"] == True)].shape[0]
        ),
    }
    return report, summary


def _summary_lines(summary: dict[str, Any]) -> list[str]:
    style_line = (
        "Delta appears tail-driven: a smaller set of outsized trades dominates total improvement."
        if summary["improvement_driven_by_tail"]
        else "Delta appears broader across trades rather than dominated by a small tail."
    )
    return [
        "# Top Delta Trade Audit",
        "",
        f"- Total delta PnL across matched trades: `{summary['total_delta_pnl']:.2f}`",
        f"- Top positive bucket delta sum: `{summary['top_positive_delta_pnl']:.2f}`",
        f"- Top negative bucket delta sum: `{summary['top_negative_delta_pnl']:.2f}`",
        f"- Top positive trades with fallback bars: `{summary['top_positive_trades_with_fallback']}`",
        f"- Top negative trades with fallback bars: `{summary['top_negative_trades_with_fallback']}`",
        style_line,
        "Tail concentration is common in trend-following systems, but strict coverage checks should confirm these tail trades are not artifacts of fallback bars.",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]


def run_top_delta_trade_audit(*, stop_diff_path: Path, top: int, output_dir: Path | None = None) -> Path:
    stop_diff = pd.read_csv(stop_diff_path)
    report, summary = build_top_delta_trade_audit(stop_diff, top)
    destination = output_dir or (stop_diff_path.parent / "top_delta_trade_audit")
    destination.mkdir(parents=True, exist_ok=True)
    report.to_csv(destination / "top_delta_trades.csv", index=False)
    with (destination / "top_delta_trades_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(destination / "summary.md", _summary_lines(summary))
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit top positive and negative delta trades from stop diff report")
    parser.add_argument("--stop-diff", required=True)
    parser.add_argument("--top", type=int, default=20)
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    destination = run_top_delta_trade_audit(
        stop_diff_path=Path(args.stop_diff),
        top=int(args.top),
        output_dir=output_dir,
    )
    print(f"Top delta trade audit saved to {destination}")


if __name__ == "__main__":
    main()
