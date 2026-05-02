from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.reports.common import MARK_PRICE_WARNING, write_markdown


def build_winner_preservation_report(trade_compare: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    if trade_compare.empty:
        summary = {
            "big_winners_count": 0,
            "huge_winners_count": 0,
            "big_winners_worsened": 0,
            "huge_winners_worsened": 0,
            "pnl_lost_on_top10pct_winners": 0.0,
            "pnl_saved_on_losers": 0.0,
            "winner_preservation_ratio": np.nan,
        }
        return pd.DataFrame(), summary

    df = trade_compare.copy()
    top10_threshold = float(df["baseline_net_pnl"].quantile(0.90))
    top5_threshold = float(df["baseline_net_pnl"].quantile(0.95))
    baseline_mfe_r = pd.to_numeric(df.get("baseline_mfe_r"), errors="coerce")
    big_mask = (df["baseline_net_pnl"] >= top10_threshold) | (baseline_mfe_r >= 3.0)
    huge_mask = (df["baseline_net_pnl"] >= top5_threshold) | (baseline_mfe_r >= 5.0)

    winners = df[big_mask].copy()
    winners["winner_bucket"] = np.where(
        huge_mask.loc[winners.index],
        "huge_winner",
        "big_winner",
    )
    winners["trade_id"] = winners["baseline_trade_id"]

    worsened_big_mask = (winners["winner_bucket"] == "big_winner") & (
        winners["defensive_net_pnl"] < winners["baseline_net_pnl"]
    )
    worsened_huge_mask = (winners["winner_bucket"] == "huge_winner") & (
        winners["defensive_net_pnl"] < winners["baseline_net_pnl"]
    )

    top10_winners = df[df["baseline_net_pnl"] >= top10_threshold].copy()
    pnl_lost_top10 = float(
        (top10_winners["baseline_net_pnl"] - top10_winners["defensive_net_pnl"]).clip(lower=0.0).sum()
    )
    losers = df[df["baseline_net_pnl"] < 0.0].copy()
    pnl_saved_losers = float(
        (losers["defensive_net_pnl"] - losers["baseline_net_pnl"]).clip(lower=0.0).sum()
    )
    big_winners = winners[winners["winner_bucket"] == "big_winner"]
    baseline_big_sum = float(big_winners["baseline_net_pnl"].sum()) if not big_winners.empty else np.nan
    defensive_big_sum = float(big_winners["defensive_net_pnl"].sum()) if not big_winners.empty else np.nan
    winner_preservation_ratio = (
        defensive_big_sum / baseline_big_sum
        if pd.notna(baseline_big_sum) and baseline_big_sum != 0.0
        else np.nan
    )

    summary = {
        "top10_winners_count": int(len(top10_winners)),
        "big_winners_count": int((winners["winner_bucket"] == "big_winner").sum()),
        "huge_winners_count": int((winners["winner_bucket"] == "huge_winner").sum()),
        "big_winners_worsened": int(worsened_big_mask.sum()),
        "huge_winners_worsened": int(worsened_huge_mask.sum()),
        "pnl_lost_on_top10pct_winners": pnl_lost_top10,
        "pnl_saved_on_losers": pnl_saved_losers,
        "winner_preservation_ratio": float(winner_preservation_ratio) if pd.notna(winner_preservation_ratio) else np.nan,
    }

    report = winners[
        [
            "trade_id",
            "side",
            "entry_time_baseline",
            "baseline_net_pnl",
            "defensive_net_pnl",
            "delta_net_pnl",
            "baseline_mfe_r",
            "defensive_mfe_r",
            "baseline_bars_held",
            "defensive_bars_held",
            "baseline_exit_reason",
            "defensive_exit_reason",
            "winner_bucket",
        ]
    ].copy()
    report = report.rename(columns={"entry_time_baseline": "entry_time"})
    return report, summary


def _summary_lines(summary: dict[str, Any]) -> list[str]:
    lines = [
        "# Winner Preservation",
        "",
        f"- Top 10% winners count: `{summary['top10_winners_count']}`.",
        f"- Big winners worsened: `{summary['big_winners_worsened']}` / `{summary['big_winners_count']}`.",
        f"- Huge winners worsened: `{summary['huge_winners_worsened']}` / `{summary['huge_winners_count']}`.",
        f"- PnL lost on top 10% winners: `{summary['pnl_lost_on_top10pct_winners']:.2f}`.",
        f"- PnL saved on losers: `{summary['pnl_saved_on_losers']:.2f}`.",
        f"- Winner preservation ratio: `{summary['winner_preservation_ratio']}`.",
        "",
        "Lower winner-preservation ratio indicates convexity truncation risk in trend-following payout tails.",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def run_winner_preservation(trade_compare_path: Path, output_dir: Path | None = None) -> Path:
    trade_compare = pd.read_csv(trade_compare_path)
    report, summary = build_winner_preservation_report(trade_compare)
    destination = output_dir or (trade_compare_path.parent / "winner_preservation")
    destination.mkdir(parents=True, exist_ok=True)
    report.to_csv(destination / "winner_preservation.csv", index=False)
    with (destination / "winner_preservation_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(destination / "summary.md", _summary_lines(summary))
    return destination / "winner_preservation.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze winner preservation from trade comparison output")
    parser.add_argument("--trade-compare", required=True)
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    output_path = run_winner_preservation(Path(args.trade_compare), output_dir=output_dir)
    print(f"Winner preservation report saved to {output_path}")


if __name__ == "__main__":
    main()
