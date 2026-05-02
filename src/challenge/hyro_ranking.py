from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def _expected_utility(df: pd.DataFrame) -> pd.Series:
    dd_usage = pd.to_numeric(df.get("median_max_daily_dd_usage_pct"), errors="coerce").fillna(0.0)
    ml_usage = pd.to_numeric(df.get("median_max_loss_usage_pct"), errors="coerce").fillna(0.0)
    return (
        pd.to_numeric(df["full_two_step_pass_rate"], errors="coerce").fillna(0.0) * 100.0
        + pd.to_numeric(df["phase1_pass_rate"], errors="coerce").fillna(0.0) * 20.0
        - pd.to_numeric(df["rule_breach_rate"], errors="coerce").fillna(0.0) * 100.0
        - pd.to_numeric(df["daily_dd_breach_rate"], errors="coerce").fillna(0.0) * 150.0
        - pd.to_numeric(df["max_loss_breach_rate"], errors="coerce").fillna(0.0) * 150.0
        - (dd_usage - 0.60).clip(lower=0.0) * 100.0
        - (ml_usage - 0.50).clip(lower=0.0) * 100.0
    )


def _conservative(df: pd.DataFrame) -> pd.Series:
    return (
        pd.to_numeric(df["full_two_step_pass_rate"], errors="coerce").fillna(0.0) * 100.0
        - pd.to_numeric(df["rule_breach_rate"], errors="coerce").fillna(0.0) * 200.0
        - pd.to_numeric(df["daily_dd_breach_rate"], errors="coerce").fillna(0.0) * 250.0
        - pd.to_numeric(df["max_loss_breach_rate"], errors="coerce").fillna(0.0) * 250.0
    )


def _summary_lines(ranked: pd.DataFrame, output: Path) -> list[str]:
    if ranked.empty:
        return ["# Hyro Ranking", "", "No rows in sweep file.", "", f"Artifacts: `{output}`"]

    top_expected = ranked.sort_values("expected_utility_score", ascending=False).head(10)
    top_cons = ranked.sort_values("conservative_score", ascending=False).head(10)
    best = top_cons.iloc[0]
    if float(best["full_two_step_pass_rate"]) <= 0.0:
        recommendation = "research_only"
    elif float(best["rule_breach_rate"]) > 0.10:
        recommendation = "research_only"
    else:
        recommendation = "challenge_candidate_with_caution"

    lines = [
        "# Hyro Expected Utility Ranking",
        "",
        "Top 10 by expected utility:",
    ]
    for _, row in top_expected.iterrows():
        lines.append(
            f"- `{row['combo_id']}` utility `{row['expected_utility_score']:.2f}`, full pass `{row['full_two_step_pass_rate']:.2%}`, breach `{row['rule_breach_rate']:.2%}`"
        )
    lines.extend(["", "Top 10 by conservative score:"])
    for _, row in top_cons.iterrows():
        lines.append(
            f"- `{row['combo_id']}` conservative `{row['conservative_score']:.2f}`, full pass `{row['full_two_step_pass_rate']:.2%}`, dd breach `{row['daily_dd_breach_rate']:.2%}`"
        )
    lines.extend(
        [
            "",
            f"Recommended candidate status: `{recommendation}`",
            "If no configuration reaches non-trivial full pass-rate with low breach-rate, keep status research_only.",
            "",
            f"Artifacts: `{output}`",
        ]
    )
    return lines


def run_hyro_ranking(sweep_path: Path) -> Path:
    df = pd.read_csv(sweep_path)
    ranked = df.copy()
    ranked["expected_utility_score"] = _expected_utility(ranked)
    ranked["conservative_score"] = _conservative(ranked)
    ranked = ranked.sort_values("expected_utility_score", ascending=False).reset_index(drop=True)
    output = sweep_path.parent
    ranked.to_csv(output / "hyro_expected_utility_ranking.csv", index=False)
    summary_text = "\n".join(_summary_lines(ranked, output)) + "\n"
    (output / "summary.md").write_text(summary_text, encoding="utf-8")
    (output / "hyro_expected_utility_summary.md").write_text(summary_text, encoding="utf-8")
    return output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Rank Hyro sweep results by challenge utility")
    parser.add_argument("--sweep", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output = run_hyro_ranking(Path(args.sweep))
    print(f"Hyro ranking saved to {output}")


if __name__ == "__main__":
    main()
