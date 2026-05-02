from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def build_window_length_summary(df: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        df.groupby(["window_months", "risk_per_trade_pct"], as_index=False)
        .agg(
            mean_phase1_pass_rate=("phase1_pass_rate", "mean"),
            mean_phase2_pass_rate=("phase2_pass_rate", "mean"),
            mean_full_two_step_pass_rate=("full_two_step_pass_rate", "mean"),
            mean_rule_breach_rate=("rule_breach_rate", "mean"),
            mean_target_not_reached_rate=("target_not_reached_rate", "mean"),
            median_days_to_phase1=("median_days_to_phase1", "median"),
            median_days_to_phase2=("median_days_to_phase2", "median"),
        )
        .sort_values(["window_months", "risk_per_trade_pct"])
        .reset_index(drop=True)
    )
    return grouped


def _summary_lines(summary: pd.DataFrame, output_dir: Path) -> list[str]:
    if summary.empty:
        return ["# Hyro Window Length Report", "", "No rows available.", "", f"Artifacts: `{output_dir}`"]
    by_window = summary.groupby("window_months", as_index=False)["mean_full_two_step_pass_rate"].mean().sort_values(
        "window_months"
    )
    best = by_window.sort_values("mean_full_two_step_pass_rate", ascending=False).iloc[0]
    lines = [
        "# Hyro Window Length Report",
        "",
        "Mean full two-step pass-rate by window:",
    ]
    for _, row in by_window.iterrows():
        lines.append(f"- `{int(row['window_months'])}m`: `{row['mean_full_two_step_pass_rate']:.2%}`")
    lines.extend(
        [
            "",
            f"Best window length in this sweep: `{int(best['window_months'])}m`",
            "If only very long windows work (18m/24m), treat the strategy as impractical for challenge timing.",
            "Practical evaluation horizon remains 6-12 months unless data proves otherwise.",
            "",
            f"Artifacts: `{output_dir}`",
        ]
    )
    return lines


def run_window_length_report(sweep_path: Path) -> Path:
    df = pd.read_csv(sweep_path)
    summary = build_window_length_summary(df)
    output_dir = sweep_path.parent
    summary.to_csv(output_dir / "window_length_summary.csv", index=False)
    summary_text = "\n".join(_summary_lines(summary, output_dir)) + "\n"
    (output_dir / "summary.md").write_text(summary_text, encoding="utf-8")
    (output_dir / "window_length_summary.md").write_text(summary_text, encoding="utf-8")
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build Hyro window-length realism report")
    parser.add_argument("--sweep", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output = run_window_length_report(Path(args.sweep))
    print(f"Window-length report saved to {output}")


if __name__ == "__main__":
    main()
