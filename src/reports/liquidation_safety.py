from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.attribution import load_trades
from src.reports.common import MARK_PRICE_WARNING, write_markdown


LIQUIDATION_COLUMNS = [
    "trade_id",
    "entry_time",
    "exit_time",
    "side",
    "entry_price",
    "exit_price",
    "qty",
    "notional",
    "equity_at_entry",
    "effective_leverage",
    "initial_stop_price",
    "stop_distance_pct",
    "estimated_liquidation_buffer_pct",
    "worst_adverse_move_pct",
    "would_touch_liquidation_approx",
]


def load_signals(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    signals = pd.read_csv(path)
    if signals.empty:
        return signals
    for column in ("open_time", "close_time"):
        if column in signals.columns:
            signals[column] = pd.to_datetime(signals[column], utc=True, format="mixed")
    for column in ("open", "high", "low", "close", "liquidation_high", "liquidation_low"):
        if column in signals.columns:
            signals[column] = pd.to_numeric(signals[column], errors="coerce")
    return signals


def _extract_trade_window(signals: pd.DataFrame, entry_time: pd.Timestamp, exit_time: pd.Timestamp) -> pd.DataFrame:
    if signals.empty or "open_time" not in signals.columns:
        return pd.DataFrame()
    window = signals[(signals["open_time"] >= entry_time) & (signals["open_time"] <= exit_time)].copy()
    return window.reset_index(drop=True)


def build_liquidation_safety_report(
    trades: pd.DataFrame,
    signals: pd.DataFrame,
    *,
    maintenance_margin_buffer_pct: float = 1.0,
    fee_buffer_pct: float = 0.2,
    low_buffer_threshold_pct: float = 10.0,
) -> tuple[pd.DataFrame, dict[str, Any], list[str]]:
    warnings: list[str] = []
    if trades.empty:
        empty = pd.DataFrame(columns=LIQUIDATION_COLUMNS)
        summary = {
            "trades": 0,
            "max_effective_leverage": None,
            "median_effective_leverage": None,
            "min_liquidation_buffer": None,
            "trades_with_low_liquidation_buffer": 0,
            "trades_that_would_touch_liquidation_approx": 0,
            "low_buffer_threshold_pct": low_buffer_threshold_pct,
        }
        return empty, summary, warnings

    if signals.empty:
        warnings.append("Signals file missing or empty: adverse move and liquidation-touch estimates are unavailable.")
    high_column = "liquidation_high" if "liquidation_high" in signals.columns else "high"
    low_column = "liquidation_low" if "liquidation_low" in signals.columns else "low"

    rows: list[dict[str, Any]] = []
    missing_window_count = 0
    for trade in trades.to_dict("records"):
        entry_time = trade.get("entry_time")
        exit_time = trade.get("exit_time")
        entry_price = trade.get("entry_price")
        exit_price = trade.get("exit_price")
        quantity = trade.get("quantity")
        side = trade.get("side")
        equity_at_entry = trade.get("entry_equity")
        initial_stop = trade.get("entry_stop_initial")

        qty = abs(float(quantity)) if pd.notna(quantity) else pd.NA
        notional = abs(float(entry_price) * float(quantity)) if pd.notna(entry_price) and pd.notna(quantity) else pd.NA
        effective_leverage = pd.NA
        if pd.notna(notional) and pd.notna(equity_at_entry) and float(equity_at_entry) > 0.0:
            effective_leverage = abs(float(notional)) / float(equity_at_entry)

        stop_distance_pct = pd.NA
        if pd.notna(initial_stop) and pd.notna(entry_price) and float(entry_price) > 0.0:
            stop_distance_pct = abs(float(entry_price) - float(initial_stop)) / float(entry_price) * 100.0

        estimated_liquidation_buffer_pct = pd.NA
        if pd.notna(effective_leverage) and float(effective_leverage) > 0.0:
            approx_liquidation_move_pct = 100.0 / float(effective_leverage)
            estimated_liquidation_buffer_pct = approx_liquidation_move_pct - maintenance_margin_buffer_pct - fee_buffer_pct

        worst_adverse_move_pct = pd.NA
        would_touch_liquidation_approx = pd.NA
        if pd.notna(entry_time) and pd.notna(exit_time):
            trade_window = _extract_trade_window(signals, entry_time, exit_time)
            if trade_window.empty:
                missing_window_count += 1
            elif side == "long":
                worst_adverse_move_pct = (float(entry_price) - float(trade_window[low_column].min())) / float(entry_price) * 100.0
            elif side == "short":
                worst_adverse_move_pct = (float(trade_window[high_column].max()) - float(entry_price)) / float(entry_price) * 100.0
            if pd.notna(worst_adverse_move_pct) and pd.notna(estimated_liquidation_buffer_pct):
                would_touch_liquidation_approx = bool(
                    float(worst_adverse_move_pct) >= float(estimated_liquidation_buffer_pct)
                )

        rows.append(
            {
                "trade_id": trade.get("trade_id"),
                "entry_time": entry_time,
                "exit_time": exit_time,
                "side": side,
                "entry_price": entry_price,
                "exit_price": exit_price,
                "qty": qty,
                "notional": notional,
                "equity_at_entry": equity_at_entry,
                "effective_leverage": effective_leverage,
                "initial_stop_price": initial_stop,
                "stop_distance_pct": stop_distance_pct,
                "estimated_liquidation_buffer_pct": estimated_liquidation_buffer_pct,
                "worst_adverse_move_pct": worst_adverse_move_pct,
                "would_touch_liquidation_approx": would_touch_liquidation_approx,
            }
        )

    if missing_window_count > 0:
        warnings.append(
            f"{missing_window_count} trades could not be matched to bar windows, so adverse move estimates are null."
        )

    report = pd.DataFrame(rows, columns=LIQUIDATION_COLUMNS)
    low_buffer_mask = report["estimated_liquidation_buffer_pct"].notna() & (
        report["estimated_liquidation_buffer_pct"] < low_buffer_threshold_pct
    )
    touch_mask = report["would_touch_liquidation_approx"] == True
    summary = {
        "trades": int(len(report)),
        "max_effective_leverage": (
            float(report["effective_leverage"].dropna().max()) if report["effective_leverage"].notna().any() else None
        ),
        "median_effective_leverage": (
            float(report["effective_leverage"].dropna().median()) if report["effective_leverage"].notna().any() else None
        ),
        "min_liquidation_buffer": (
            float(report["estimated_liquidation_buffer_pct"].dropna().min())
            if report["estimated_liquidation_buffer_pct"].notna().any()
            else None
        ),
        "trades_with_low_liquidation_buffer": int(low_buffer_mask.sum()),
        "trades_that_would_touch_liquidation_approx": int(touch_mask.sum()),
        "low_buffer_threshold_pct": low_buffer_threshold_pct,
        "warnings": warnings,
    }
    return report, summary, warnings


def _summary_lines(summary: dict[str, Any], warnings: list[str]) -> list[str]:
    lines = [
        "# Liquidation Safety",
        "",
        f"- Trades analyzed: `{summary['trades']}`",
        f"- Max effective leverage: `{summary['max_effective_leverage']}`",
        f"- Median effective leverage: `{summary['median_effective_leverage']}`",
        f"- Min liquidation buffer: `{summary['min_liquidation_buffer']}`",
        f"- Trades with low liquidation buffer (< `{summary['low_buffer_threshold_pct']:.1f}%`): `{summary['trades_with_low_liquidation_buffer']}`",
        f"- Trades that would touch liquidation approx: `{summary['trades_that_would_touch_liquidation_approx']}`",
        "",
    ]
    if warnings:
        lines.extend(["## Warnings", ""])
        lines.extend([f"- {warning}" for warning in warnings])
        lines.append("")
    lines.extend(["## Mark Price Limitation", "", MARK_PRICE_WARNING])
    return lines


def save_liquidation_safety_artifacts(
    trades: pd.DataFrame,
    signals: pd.DataFrame,
    output_dir: Path,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    report, summary, warnings = build_liquidation_safety_report(trades, signals)
    report.to_csv(output_dir / "liquidation_safety.csv", index=False)
    with (output_dir / "liquidation_safety_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(output_dir / "liquidation_safety_summary.md", _summary_lines(summary, warnings))
    return report, summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build liquidation and leverage safety report for an existing run")
    parser.add_argument("--run", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_dir = Path(args.run)
    trades = load_trades(run_dir / "trades.csv")
    signals = load_signals(run_dir / "signals.csv")
    save_liquidation_safety_artifacts(trades=trades, signals=signals, output_dir=run_dir)
    print(f"Liquidation safety artifacts saved to {run_dir}")


if __name__ == "__main__":
    main()
