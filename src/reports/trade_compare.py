from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.attribution import load_trades
from src.reports.common import MARK_PRICE_WARNING, load_timeframe_delta, write_markdown


EPSILON = 1e-9
SIGNAL_COLUMNS = ("signal_id", "entry_signal_id", "entry_signal", "signal")


def load_optional_trade_metrics(run_dir: Path, filename: str) -> pd.DataFrame:
    path = run_dir / filename
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if df.empty:
        return df
    if "trade_id" in df.columns:
        df["trade_id"] = pd.to_numeric(df["trade_id"], errors="coerce")
    return df


def enrich_trade_fields(trades: pd.DataFrame, run_dir: Path) -> pd.DataFrame:
    if trades.empty:
        return trades.copy()

    enriched = trades.copy()
    if "symbol" not in enriched.columns:
        enriched["symbol"] = "BTCUSDT"

    fallback_sources = [
        load_optional_trade_metrics(run_dir, "trade_attribution.csv"),
        load_optional_trade_metrics(run_dir, "mfe_mae.csv"),
    ]
    missing_fields = [field for field in ("mfe_r", "mae_r") if field not in enriched.columns]
    if missing_fields and "trade_id" in enriched.columns:
        for source in fallback_sources:
            if source.empty or "trade_id" not in source.columns:
                continue
            available = [field for field in missing_fields if field in source.columns]
            if not available:
                continue
            merge_fields = ["trade_id", *available]
            enriched = enriched.merge(source[merge_fields], on="trade_id", how="left", suffixes=("", "_fallback"))
            for field in available:
                fallback_field = f"{field}_fallback"
                if field not in enriched.columns:
                    enriched[field] = enriched[fallback_field]
                else:
                    enriched[field] = enriched[field].where(enriched[field].notna(), enriched[fallback_field])
                enriched = enriched.drop(columns=[fallback_field])
    return enriched


def choose_signal_column(df: pd.DataFrame) -> str | None:
    for column in SIGNAL_COLUMNS:
        if column in df.columns and df[column].notna().any():
            return column
    return None


def _classify_match(row: dict[str, Any]) -> str:
    baseline = float(row["baseline_net_pnl"])
    defensive = float(row["defensive_net_pnl"])
    delta = defensive - baseline
    defensive_exit_reason = str(row["defensive_exit_reason"] or "").lower()

    if baseline < 0.0 and defensive >= -EPSILON:
        return "breakeven_saved"
    if baseline < 0.0 and defensive > baseline + EPSILON:
        return "loser_saved"
    if baseline > 0.0 and defensive < baseline * 0.75 - EPSILON:
        return "big_winner_cut"
    if "breakeven" in defensive_exit_reason and baseline > defensive + EPSILON and baseline > 0.0:
        return "breakeven_hurt"
    if delta > EPSILON:
        return "improved"
    if delta < -EPSILON:
        return "worsened"
    return "unchanged"


def match_trades(
    baseline_trades: pd.DataFrame,
    defensive_trades: pd.DataFrame,
    *,
    entry_tolerance: pd.Timedelta,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    if baseline_trades.empty or defensive_trades.empty:
        summary = {
            "matched_trades": 0,
            "unmatched_baseline_trades": int(len(baseline_trades)),
            "unmatched_defensive_trades": int(len(defensive_trades)),
            "total_delta_pnl": 0.0,
            "median_delta_pnl": 0.0,
            "mean_delta_pnl": 0.0,
            "improved_trades": 0,
            "worsened_trades": 0,
            "unchanged_trades": 0,
            "big_winners_cut_count": 0,
            "losers_saved_count": 0,
            "breakeven_saved_count": 0,
            "breakeven_hurt_count": 0,
        }
        return pd.DataFrame(), summary

    baseline_signal_column = choose_signal_column(baseline_trades)
    defensive_signal_column = choose_signal_column(defensive_trades)
    unmatched_defensive = set(defensive_trades.index.tolist())
    rows: list[dict[str, Any]] = []

    ordered_baseline = baseline_trades.sort_values("entry_time").reset_index(drop=False)
    for _, baseline_row in ordered_baseline.iterrows():
        candidates = defensive_trades.loc[list(unmatched_defensive)].copy()
        candidates = candidates[
            (candidates["symbol"] == baseline_row["symbol"])
            & (candidates["side"] == baseline_row["side"])
        ]
        if candidates.empty:
            continue

        entry_delta = (candidates["entry_time"] - baseline_row["entry_time"]).abs()
        candidates = candidates[entry_delta <= entry_tolerance]
        if candidates.empty:
            continue

        if baseline_signal_column and defensive_signal_column:
            baseline_signal = baseline_row.get(baseline_signal_column)
            if pd.notna(baseline_signal):
                same_signal = candidates[defensive_signal_column] == baseline_signal
                if same_signal.any():
                    candidates = candidates[same_signal]

        entry_delta = (candidates["entry_time"] - baseline_row["entry_time"]).abs()
        chosen_index = entry_delta.sort_values().index[0]
        unmatched_defensive.remove(chosen_index)
        defensive_row = defensive_trades.loc[chosen_index]

        row = {
            "match_id": len(rows) + 1,
            "baseline_trade_id": baseline_row.get("trade_id"),
            "defensive_trade_id": defensive_row.get("trade_id"),
            "symbol": baseline_row.get("symbol"),
            "side": baseline_row.get("side"),
            "entry_time_baseline": baseline_row.get("entry_time"),
            "entry_time_defensive": defensive_row.get("entry_time"),
            "exit_time_baseline": baseline_row.get("exit_time"),
            "exit_time_defensive": defensive_row.get("exit_time"),
            "baseline_entry_price": baseline_row.get("entry_price"),
            "defensive_entry_price": defensive_row.get("entry_price"),
            "baseline_exit_price": baseline_row.get("exit_price"),
            "defensive_exit_price": defensive_row.get("exit_price"),
            "baseline_net_pnl": baseline_row.get("net_pnl"),
            "defensive_net_pnl": defensive_row.get("net_pnl"),
            "delta_net_pnl": float(defensive_row.get("net_pnl")) - float(baseline_row.get("net_pnl")),
            "baseline_return_pct": baseline_row.get("return_pct"),
            "defensive_return_pct": defensive_row.get("return_pct"),
            "delta_return_pct": float(defensive_row.get("return_pct")) - float(baseline_row.get("return_pct")),
            "baseline_mfe_r": baseline_row.get("mfe_r", pd.NA),
            "defensive_mfe_r": defensive_row.get("mfe_r", pd.NA),
            "baseline_mae_r": baseline_row.get("mae_r", pd.NA),
            "defensive_mae_r": defensive_row.get("mae_r", pd.NA),
            "baseline_bars_held": baseline_row.get("bars_held"),
            "defensive_bars_held": defensive_row.get("bars_held"),
            "baseline_exit_reason": baseline_row.get("exit_reason"),
            "defensive_exit_reason": defensive_row.get("exit_reason"),
        }
        row["classification"] = _classify_match(row)
        rows.append(row)

    comparison = pd.DataFrame(rows)
    if comparison.empty:
        summary = {
            "matched_trades": 0,
            "unmatched_baseline_trades": int(len(baseline_trades)),
            "unmatched_defensive_trades": int(len(defensive_trades)),
            "total_delta_pnl": 0.0,
            "median_delta_pnl": 0.0,
            "mean_delta_pnl": 0.0,
            "improved_trades": 0,
            "worsened_trades": 0,
            "unchanged_trades": 0,
            "big_winners_cut_count": 0,
            "losers_saved_count": 0,
            "breakeven_saved_count": 0,
            "breakeven_hurt_count": 0,
        }
        return comparison, summary

    losers_saved_mask = (comparison["baseline_net_pnl"] < 0.0) & (
        comparison["defensive_net_pnl"] > comparison["baseline_net_pnl"] + EPSILON
    )
    breakeven_saved_mask = (comparison["baseline_net_pnl"] < 0.0) & (comparison["defensive_net_pnl"] >= -EPSILON)
    big_winner_cut_mask = (comparison["baseline_net_pnl"] > 0.0) & (
        comparison["defensive_net_pnl"] < comparison["baseline_net_pnl"] * 0.75 - EPSILON
    )
    breakeven_hurt_mask = (
        comparison["defensive_exit_reason"].fillna("").str.contains("breakeven", case=False)
        & (comparison["baseline_net_pnl"] > comparison["defensive_net_pnl"] + EPSILON)
        & (comparison["baseline_net_pnl"] > 0.0)
    )

    summary = {
        "matched_trades": int(len(comparison)),
        "unmatched_baseline_trades": int(len(baseline_trades) - len(comparison)),
        "unmatched_defensive_trades": int(len(unmatched_defensive)),
        "total_delta_pnl": float(comparison["delta_net_pnl"].sum()),
        "median_delta_pnl": float(comparison["delta_net_pnl"].median()),
        "mean_delta_pnl": float(comparison["delta_net_pnl"].mean()),
        "improved_trades": int((comparison["delta_net_pnl"] > EPSILON).sum()),
        "worsened_trades": int((comparison["delta_net_pnl"] < -EPSILON).sum()),
        "unchanged_trades": int((comparison["delta_net_pnl"].abs() <= EPSILON).sum()),
        "big_winners_cut_count": int(big_winner_cut_mask.sum()),
        "losers_saved_count": int(losers_saved_mask.sum()),
        "breakeven_saved_count": int(breakeven_saved_mask.sum()),
        "breakeven_hurt_count": int(breakeven_hurt_mask.sum()),
    }
    return comparison, summary


def _build_summary_lines(summary: dict[str, Any], comparison: pd.DataFrame) -> list[str]:
    if comparison.empty:
        lines = [
            "# Trade Comparison",
            "",
            "No matched trades were found between baseline and defensive runs.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
        return lines

    improved_share = float((comparison["delta_net_pnl"] > EPSILON).mean())
    broad_improvement = improved_share >= 0.55 and summary["median_delta_pnl"] > 0.0
    concentration_line = (
        "Defensive improvement looks broad-based across many matched trades."
        if broad_improvement
        else "Defensive improvement is concentrated in a narrower subset of trades rather than across the whole book."
    )
    lines = [
        "# Trade Comparison",
        "",
        f"- Matched trades: `{summary['matched_trades']}`",
        f"- Unmatched baseline trades: `{summary['unmatched_baseline_trades']}`",
        f"- Unmatched defensive trades: `{summary['unmatched_defensive_trades']}`",
        f"- Total delta net PnL: `{summary['total_delta_pnl']:.2f}`",
        f"- Mean delta net PnL: `{summary['mean_delta_pnl']:.2f}`",
        f"- Median delta net PnL: `{summary['median_delta_pnl']:.2f}`",
        "",
        concentration_line,
        "",
        f"Losers saved: `{summary['losers_saved_count']}` trades. Breakeven or better saves: `{summary['breakeven_saved_count']}`.",
        f"Big winners cut: `{summary['big_winners_cut_count']}` trades. Breakeven hurt on profitable trends: `{summary['breakeven_hurt_count']}` trades.",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def default_output_dir(baseline_run: Path, defensive_run: Path) -> Path:
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    return Path("runs") / f"trade_compare_{baseline_run.name}_vs_{defensive_run.name}_{timestamp}"


def run_trade_compare(
    baseline_run: Path,
    defensive_run: Path,
    *,
    entry_tolerance_bars: int,
    output_dir: Path | None = None,
) -> Path:
    baseline_trades = enrich_trade_fields(load_trades(baseline_run / "trades.csv"), baseline_run)
    defensive_trades = enrich_trade_fields(load_trades(defensive_run / "trades.csv"), defensive_run)

    baseline_delta = load_timeframe_delta(baseline_run)
    defensive_delta = load_timeframe_delta(defensive_run)
    tolerance = max(baseline_delta, defensive_delta) * int(entry_tolerance_bars)

    comparison, summary = match_trades(
        baseline_trades=baseline_trades,
        defensive_trades=defensive_trades,
        entry_tolerance=tolerance,
    )

    destination = output_dir or default_output_dir(baseline_run, defensive_run)
    destination.mkdir(parents=True, exist_ok=False)
    comparison.to_csv(destination / "trade_compare.csv", index=False)
    with (destination / "trade_compare_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(destination / "summary.md", _build_summary_lines(summary, comparison))
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compare baseline vs defensive trades for two completed runs")
    parser.add_argument("--baseline-run", required=True)
    parser.add_argument("--defensive-run", required=True)
    parser.add_argument("--entry-tolerance-bars", type=int, default=1)
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    destination = run_trade_compare(
        baseline_run=Path(args.baseline_run),
        defensive_run=Path(args.defensive_run),
        entry_tolerance_bars=args.entry_tolerance_bars,
        output_dir=output_dir,
    )
    print(f"Trade comparison artifacts saved to {destination}")


if __name__ == "__main__":
    main()
