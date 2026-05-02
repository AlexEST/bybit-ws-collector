from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.reports.common import MARK_PRICE_WARNING, write_markdown


def _normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    df = frame.copy()
    rename_map = {
        "execution.taker_fee_bps": "fee_bps",
        "execution.slippage_bps": "slippage_bps",
        "scenario_name": "scenario",
    }
    df = df.rename(columns=rename_map)
    return df


def cost_fragility_penalty(group: pd.DataFrame) -> float:
    zero_slip = group[group["slippage_bps"] == 0.0]
    nonzero_slip = group[group["slippage_bps"] > 0.0]
    if zero_slip.empty:
        return 0.0
    median_zero = float(zero_slip["cagr"].median())
    if nonzero_slip.empty:
        return max(0.0, median_zero)
    median_nonzero = float(nonzero_slip["cagr"].median())
    positive_rate_zero = float((zero_slip["cagr"] > 0.0).mean())
    positive_rate_nonzero = float((nonzero_slip["cagr"] > 0.0).mean())
    return max(0.0, median_zero - median_nonzero) + max(0.0, positive_rate_zero - positive_rate_nonzero) * 0.5


def _score_group(group: pd.DataFrame) -> dict[str, float]:
    median_cagr = float(group["cagr"].median())
    median_sharpe = float(group["sharpe"].median())
    worst_maxdd = float(group["max_drawdown"].min())
    penalty = cost_fragility_penalty(group)
    score = median_cagr + 0.5 * median_sharpe - abs(worst_maxdd) * 0.5 - penalty
    return {
        "median_cagr_across_costs": median_cagr,
        "median_sharpe_across_costs": median_sharpe,
        "worst_maxdd": worst_maxdd,
        "cost_fragility_penalty": penalty,
        "score": score,
    }


def _segment_rows(df: pd.DataFrame, segment_name: str) -> pd.DataFrame:
    if segment_name == "all_costs":
        return df
    if segment_name == "realistic_costs":
        return df[(df["fee_bps"] >= 5.0) & (df["slippage_bps"] >= 5.0)]
    if segment_name == "stress_costs":
        return df[df["slippage_bps"] >= 10.0]
    raise ValueError(f"Unsupported segment: {segment_name}")


def build_cost_aware_ranking(stress_summary: pd.DataFrame) -> pd.DataFrame:
    df = _normalize_columns(stress_summary)
    required_columns = {"config_name", "fee_bps", "slippage_bps", "cagr", "sharpe", "max_drawdown"}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Stress summary is missing required columns: {sorted(missing)}")

    rows: list[dict[str, float | str]] = []
    for segment in ("all_costs", "realistic_costs", "stress_costs"):
        segment_df = _segment_rows(df, segment)
        if segment_df.empty:
            continue
        for config_name, group in segment_df.groupby("config_name"):
            row = {
                "segment": segment,
                "config_name": config_name,
                "rows": int(len(group)),
            }
            row.update(_score_group(group))
            rows.append(row)
    ranking = pd.DataFrame(rows)
    if ranking.empty:
        return ranking
    return ranking.sort_values(["segment", "score"], ascending=[True, False]).reset_index(drop=True)


def _summary_lines(ranking: pd.DataFrame) -> list[str]:
    lines = [
        "# Cost-Aware Ranking",
        "",
    ]
    if ranking.empty:
        lines.append("No ranking rows were produced from the provided stress summary.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines

    for segment in ("all_costs", "realistic_costs", "stress_costs"):
        segment_rows = ranking[ranking["segment"] == segment].sort_values("score", ascending=False)
        if segment_rows.empty:
            continue
        winner = segment_rows.iloc[0]
        lines.append(
            f"- `{segment}` winner: `{winner['config_name']}` with score `{winner['score']:.4f}`."
        )
        if {"baseline", "defensive_combo"}.issubset(set(segment_rows["config_name"].tolist())):
            baseline_score = float(segment_rows[segment_rows["config_name"] == "baseline"]["score"].iloc[0])
            defensive_score = float(segment_rows[segment_rows["config_name"] == "defensive_combo"]["score"].iloc[0])
            delta = defensive_score - baseline_score
            if delta > 0.0:
                lines.append(f"  defensive leads by `{abs(delta):.4f}` score delta.")
            elif delta < 0.0:
                lines.append(f"  baseline leads by `{abs(delta):.4f}` score delta.")
            else:
                lines.append("  baseline and defensive are tied by score.")

    lines.extend(
        [
            "",
            "Penalty increases when CAGR profile collapses outside 0 bps slippage, so this ranking explicitly rewards robustness under realistic execution costs.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def run_cost_aware_ranking(stress_path: Path, output_dir: Path | None = None) -> Path:
    stress_summary = pd.read_csv(stress_path)
    ranking = build_cost_aware_ranking(stress_summary)
    destination = output_dir or (stress_path.parent / "cost_aware_ranking")
    destination.mkdir(parents=True, exist_ok=True)
    ranking.to_csv(destination / "cost_aware_ranking.csv", index=False)
    write_markdown(destination / "summary.md", _summary_lines(ranking))
    return destination / "cost_aware_ranking.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build cost-aware ranking from execution stress summary")
    parser.add_argument("--stress", required=True)
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    path = run_cost_aware_ranking(Path(args.stress), output_dir=output_dir)
    print(f"Cost-aware ranking saved to {path}")


if __name__ == "__main__":
    main()
