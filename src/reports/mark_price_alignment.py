from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd

from src.data.storage import load_klines, load_mark_klines
from src.reports.common import MARK_PRICE_WARNING, write_markdown


def _safe_pct_diff(last_values: pd.Series, mark_values: pd.Series) -> pd.Series:
    denominator = mark_values.replace(0.0, pd.NA)
    return (last_values - mark_values) / denominator * 100.0


def build_alignment_frame(last_bars: pd.DataFrame, mark_bars: pd.DataFrame) -> pd.DataFrame:
    left = last_bars[["open_time", "open", "high", "low", "close"]].copy()
    right = mark_bars[["open_time", "open", "high", "low", "close"]].copy()
    left = left.rename(
        columns={
            "open_time": "timestamp",
            "open": "last_open",
            "high": "last_high",
            "low": "last_low",
            "close": "last_close",
        }
    )
    right = right.rename(
        columns={
            "open_time": "timestamp",
            "open": "mark_open",
            "high": "mark_high",
            "low": "mark_low",
            "close": "mark_close",
        }
    )
    merged = left.merge(right, on="timestamp", how="inner")
    if merged.empty:
        return merged
    merged["close_diff_pct"] = _safe_pct_diff(merged["last_close"], merged["mark_close"])
    merged["high_diff_pct"] = _safe_pct_diff(merged["last_high"], merged["mark_high"])
    merged["low_diff_pct"] = _safe_pct_diff(merged["last_low"], merged["mark_low"])
    last_range = merged["last_high"] - merged["last_low"]
    mark_range = (merged["mark_high"] - merged["mark_low"]).replace(0.0, pd.NA)
    merged["range_diff_pct"] = (last_range - mark_range) / mark_range * 100.0
    return merged


def build_summary(frame: pd.DataFrame) -> dict[str, Any]:
    if frame.empty:
        return {
            "bars": 0,
            "mean_abs_close_diff_pct": None,
            "p95_abs_close_diff_pct": None,
            "p99_abs_close_diff_pct": None,
            "max_abs_close_diff_pct": None,
            "bars_with_close_diff_gt_0_10pct": 0,
            "bars_with_close_diff_gt_0_25pct": 0,
            "bars_with_close_diff_gt_0_50pct": 0,
        }
    abs_close = frame["close_diff_pct"].abs()
    return {
        "bars": int(len(frame)),
        "mean_abs_close_diff_pct": float(abs_close.mean()),
        "p95_abs_close_diff_pct": float(abs_close.quantile(0.95)),
        "p99_abs_close_diff_pct": float(abs_close.quantile(0.99)),
        "max_abs_close_diff_pct": float(abs_close.max()),
        "bars_with_close_diff_gt_0_10pct": int((abs_close > 0.10).sum()),
        "bars_with_close_diff_gt_0_25pct": int((abs_close > 0.25).sum()),
        "bars_with_close_diff_gt_0_50pct": int((abs_close > 0.50).sum()),
    }


def _plot_alignment(frame: pd.DataFrame, plots_dir: Path) -> None:
    plots_dir.mkdir(parents=True, exist_ok=True)
    if frame.empty:
        return
    plt.figure(figsize=(12, 6))
    plt.plot(frame["timestamp"], frame["close_diff_pct"], label="Close Diff % (last - mark)")
    plt.axhline(0.0, color="black", linewidth=0.8, alpha=0.6)
    plt.title("Last vs Mark Close Spread (%)")
    plt.xlabel("Timestamp")
    plt.ylabel("Percent")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "close_spread.png", dpi=150)
    plt.close()

    plt.figure(figsize=(12, 6))
    plt.plot(frame["timestamp"], frame["high_diff_pct"], label="High Diff %")
    plt.plot(frame["timestamp"], frame["low_diff_pct"], label="Low Diff %")
    plt.axhline(0.0, color="black", linewidth=0.8, alpha=0.6)
    plt.title("Last vs Mark High/Low Spread (%)")
    plt.xlabel("Timestamp")
    plt.ylabel("Percent")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(plots_dir / "high_low_spread.png", dpi=150)
    plt.close()


def _summary_lines(summary: dict[str, Any]) -> list[str]:
    lines = [
        "# Mark Price Alignment",
        "",
        f"- Bars compared: `{summary['bars']}`",
        f"- Mean abs close diff: `{summary['mean_abs_close_diff_pct']}`%",
        f"- P95 abs close diff: `{summary['p95_abs_close_diff_pct']}`%",
        f"- P99 abs close diff: `{summary['p99_abs_close_diff_pct']}`%",
        f"- Max abs close diff: `{summary['max_abs_close_diff_pct']}`%",
        f"- Bars with |close diff| > 0.10%: `{summary['bars_with_close_diff_gt_0_10pct']}`",
        f"- Bars with |close diff| > 0.25%: `{summary['bars_with_close_diff_gt_0_25pct']}`",
        f"- Bars with |close diff| > 0.50%: `{summary['bars_with_close_diff_gt_0_50pct']}`",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def default_output_dir(symbol: str, timeframe: str) -> Path:
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    return Path("runs") / f"mark_price_alignment_{symbol}_{timeframe}_{timestamp}"


def run_mark_price_alignment(
    *,
    symbol: str,
    timeframe: str,
    output_dir: Path | None = None,
    last_klines_path: Path | None = None,
    mark_klines_path: Path | None = None,
) -> Path:
    last_path = last_klines_path or Path(f"data/raw/klines/{symbol}_{timeframe}.csv")
    mark_path = mark_klines_path or Path(f"data/raw/mark_klines/{symbol}_{timeframe}.csv")
    last_bars = load_klines(last_path)
    mark_bars = load_mark_klines(mark_path)
    alignment = build_alignment_frame(last_bars, mark_bars)
    summary = build_summary(alignment)

    destination = output_dir or default_output_dir(symbol, timeframe)
    destination.mkdir(parents=True, exist_ok=False)
    alignment.to_csv(destination / "mark_price_alignment.csv", index=False)
    with (destination / "mark_price_alignment_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    _plot_alignment(alignment, destination / "plots")
    write_markdown(destination / "summary.md", _summary_lines(summary))
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compare last-price and mark-price klines alignment")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--timeframe", default="4h")
    parser.add_argument("--output-dir")
    parser.add_argument("--last-klines-path")
    parser.add_argument("--mark-klines-path")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    last_path = Path(args.last_klines_path) if args.last_klines_path else None
    mark_path = Path(args.mark_klines_path) if args.mark_klines_path else None
    destination = run_mark_price_alignment(
        symbol=args.symbol,
        timeframe=args.timeframe,
        output_dir=output_dir,
        last_klines_path=last_path,
        mark_klines_path=mark_path,
    )
    print(f"Mark-price alignment artifacts saved to {destination}")


if __name__ == "__main__":
    main()
