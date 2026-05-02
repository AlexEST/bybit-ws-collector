from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import pandas as pd


def _best_row(df: pd.DataFrame) -> pd.Series:
    if df.empty:
        return pd.Series(dtype=object)
    scored = df.copy()
    scored["score"] = (
        scored["target_reached"].astype(float) * 100.0
        + pd.to_numeric(scored["profit_factor"], errors="coerce").fillna(0.0) * 10.0
        + pd.to_numeric(scored["total_return_pct"], errors="coerce").fillna(0.0)
        + pd.to_numeric(scored["max_drawdown_pct"], errors="coerce").fillna(-9999.0)
    )
    return scored.sort_values("score", ascending=False).iloc[0]


def run_strategy_comparison(sweep_dirs_csv: str) -> Path:
    sweep_dirs = [Path(item.strip()) for item in sweep_dirs_csv.split(",") if item.strip()]
    rows: list[dict[str, Any]] = []
    for directory in sweep_dirs:
        sweep_path = directory / "sweep_results.csv"
        if not sweep_path.exists():
            continue
        sweep = pd.read_csv(sweep_path)
        if sweep.empty:
            continue
        strategy_name = str(sweep["strategy_name"].iloc[0])
        best = _best_row(sweep)
        oos_path = directory / "oos_validation.csv"
        robust_count = 0
        best_oos = "not_run"
        if oos_path.exists():
            oos = pd.read_csv(oos_path)
            robust_count = int(oos["candidate_id"].nunique()) if not oos.empty else 0
            best_oos = "passed" if (not oos.empty and bool(oos["candidate_passed_oos"].any())) else "failed"
        rows.append(
            {
                "strategy_name": strategy_name,
                "best_2024_total_return": best.get("total_return_pct", pd.NA),
                "best_2024_target_reached": best.get("target_reached", pd.NA),
                "best_2024_days_to_target": best.get("days_to_reach_10pct_profit_target", pd.NA),
                "best_2024_profit_factor": best.get("profit_factor", pd.NA),
                "best_2024_max_drawdown": best.get("max_drawdown_pct", pd.NA),
                "best_2024_max_daily_drawdown": best.get("max_daily_drawdown_pct", pd.NA),
                "best_2024_trades": best.get("number_of_trades", pd.NA),
                "best_oos_status": best_oos,
                "robust_candidate_count": robust_count,
                "notes": "",
            }
        )
    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("No sweep directories with sweep_results.csv were found")
    output_dir = sweep_dirs[0].parent
    result.to_csv(output_dir / "strategy_comparison.csv", index=False)

    best_strategy = result.sort_values("best_2024_total_return", ascending=False).iloc[0]["strategy_name"]
    lines = [
        "# Intraday Strategy Comparison",
        "",
        f"- Strategies compared: `{len(result)}`",
        f"- Best 2024 return strategy: `{best_strategy}`",
        "",
        "Assessment:",
        "- Strategy is promising only if OOS passes with DD constraints and realistic slippage.",
        "- If all candidates fail OOS or trigger DD stops, decision remains do_not_buy_challenge.",
        "",
        f"Artifacts: `{output_dir}`",
    ]
    (output_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compare intraday strategy sweeps")
    parser.add_argument("--sweeps", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output = run_strategy_comparison(args.sweeps)
    print(f"Comparison saved to {output}")


if __name__ == "__main__":
    main()
