"""CLI entry to run CVD-divergence base-rate test on a directory of trade Parquet files.

Example (local):
    python -m src.research_intraday.run_cvd_divergence \
        --trades-root data/live/bybit_trades \
        --output-dir runs/cvd_divergence/<date>

Example (Railway, via base64 SSH):
    railway ssh "python -m src.research_intraday.run_cvd_divergence --trades-root /data/bybit_trades --output-dir /tmp/cvd_out"
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from src.research_intraday.cvd_divergence import (
    base_rate_summary,
    compute_cvd,
    compute_minute_bars,
    detect_swings_zigzag,
    evaluate_random_baseline,
    evaluate_swing_divergences,
)


def _list_parquet(trades_root: Path) -> list[Path]:
    return sorted(trades_root.glob("*.parquet"))


def run_for_directory(
    trades_root: Path,
    output_dir: Path,
    *,
    min_reversal_pct: float,
    lookback_bars: int,
    n_random_samples: int,
    seed: int,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    files = _list_parquet(trades_root)
    if not files:
        raise FileNotFoundError(f"No parquet files in {trades_root}")
    per_day: list[dict[str, object]] = []
    all_swings: list[pd.DataFrame] = []
    all_random: list[pd.DataFrame] = []
    for path in files:
        trades = pd.read_parquet(path)
        if trades.empty:
            continue
        bars = compute_minute_bars(trades)
        bars_cvd = compute_cvd(bars, reset_daily=True)
        swings = detect_swings_zigzag(bars_cvd["close"], min_reversal_pct=min_reversal_pct)
        swing_div = evaluate_swing_divergences(bars_cvd, swings, lookback_bars=lookback_bars)
        random_baseline = evaluate_random_baseline(
            bars_cvd,
            swing_indices=swings["index_pos"].tolist() if not swings.empty else [],
            n_samples=n_random_samples,
            lookback_bars=lookback_bars,
            seed=seed,
        )
        day_summary = base_rate_summary(swing_div, random_baseline)
        day_summary["day"] = path.stem
        day_summary["minute_bars"] = int(len(bars_cvd))
        per_day.append(day_summary)
        if not swing_div.empty:
            swing_div = swing_div.assign(day=path.stem)
            all_swings.append(swing_div)
        if not random_baseline.empty:
            random_baseline = random_baseline.assign(day=path.stem)
            all_random.append(random_baseline)

    swings_combined = pd.concat(all_swings, ignore_index=True) if all_swings else pd.DataFrame()
    random_combined = pd.concat(all_random, ignore_index=True) if all_random else pd.DataFrame()
    aggregate = base_rate_summary(swings_combined, random_combined)
    aggregate["per_day"] = per_day

    swings_combined.to_csv(output_dir / "swing_divergences.csv", index=False)
    random_combined.to_csv(output_dir / "random_baseline.csv", index=False)
    with (output_dir / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(aggregate, handle, indent=2, default=str)

    md_lines = [
        "# CVD Divergence Base-Rate Report",
        "",
        f"- Trades root: `{trades_root}`",
        f"- Days analyzed: `{len(per_day)}`",
        f"- Min swing reversal threshold: `{min_reversal_pct}%`",
        f"- Lookback window: `{lookback_bars}` minutes",
        f"- Random baseline samples per day: `{n_random_samples}` (excluded radius {30} bars around swings)",
        "",
        "## Aggregate",
        "",
        f"- Total swings detected: `{aggregate['n_swings']}`",
        f"- Swing divergence rate: **`{aggregate['swing_divergence_rate']:.2%}`** ({aggregate['n_swing_divergences']}/{aggregate['n_swings']})",
        f"- Random divergence rate (null): `{aggregate['random_divergence_rate']:.2%}` ({aggregate['n_random_divergences']}/{aggregate['n_random_samples']})",
        f"- **Lift (swing - random): `{aggregate['lift']:+.2%}`**",
        "",
        "## Per day",
        "",
        "| Day | Bars | Swings | Swing div % | Random div % | Lift |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in per_day:
        md_lines.append(
            f"| {row['day']} | {row['minute_bars']} | {row['n_swings']} | "
            f"{row['swing_divergence_rate']:.1%} | {row['random_divergence_rate']:.1%} | "
            f"{row['lift']:+.1%} |"
        )
    md_lines.append("")
    md_lines.append("## Interpretation gates")
    md_lines.append("")
    md_lines.append("- Lift >= +20% on >=30 swings -> strong signal, justify tardis purchase.")
    md_lines.append("- Lift in [+5%, +20%] on small sample -> inconclusive, collect more days.")
    md_lines.append("- Lift <= +5% or negative -> CVD-on-1m has no measurable edge; reconsider scope.")
    (output_dir / "summary.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return aggregate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CVD divergence base-rate test on Bybit publicTrade Parquet")
    parser.add_argument("--trades-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--min-reversal-pct", type=float, default=1.5)
    parser.add_argument("--lookback-bars", type=int, default=60)
    parser.add_argument("--n-random-samples", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    summary = run_for_directory(
        Path(args.trades_root),
        Path(args.output_dir),
        min_reversal_pct=args.min_reversal_pct,
        lookback_bars=args.lookback_bars,
        n_random_samples=args.n_random_samples,
        seed=args.seed,
    )
    print(f"Days: {len(summary['per_day'])}")
    print(f"Swings: {summary['n_swings']}, divergent: {summary['n_swing_divergences']} ({summary['swing_divergence_rate']:.1%})")
    print(f"Random samples: {summary['n_random_samples']}, divergent: {summary['n_random_divergences']} ({summary['random_divergence_rate']:.1%})")
    print(f"Lift: {summary['lift']:+.2%}")


if __name__ == "__main__":
    main()
