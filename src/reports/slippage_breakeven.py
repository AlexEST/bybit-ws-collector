from __future__ import annotations

import argparse
from pathlib import Path
from typing import Callable

import pandas as pd

from src.reports.common import MARK_PRICE_WARNING, write_markdown


def _normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    df = frame.copy()
    return df.rename(
        columns={
            "execution.taker_fee_bps": "fee_bps",
            "execution.slippage_bps": "slippage_bps",
        }
    )


def _max_slippage(group: pd.DataFrame, condition: Callable[[pd.DataFrame], pd.Series]) -> float | None:
    ordered = group.sort_values("slippage_bps")
    eligible = ordered[condition(ordered)]
    if eligible.empty:
        return None
    return float(eligible["slippage_bps"].max())


def build_slippage_breakeven(stress_summary: pd.DataFrame) -> pd.DataFrame:
    df = _normalize_columns(stress_summary)
    required_columns = {"config_name", "fee_bps", "slippage_bps", "cagr", "sharpe", "profit_factor", "calmar"}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"Stress summary missing required columns: {sorted(missing)}")

    rows: list[dict[str, float | str | None]] = []
    for (config_name, fee_bps), group in df.groupby(["config_name", "fee_bps"]):
        rows.append(
            {
                "config_name": config_name,
                "fee_bps": float(fee_bps),
                "max_slippage_bps_with_positive_CAGR": _max_slippage(group, lambda frame: frame["cagr"] > 0.0),
                "max_slippage_bps_with_positive_Sharpe": _max_slippage(group, lambda frame: frame["sharpe"] > 0.0),
                "max_slippage_bps_with_profit_factor_above_1": _max_slippage(group, lambda frame: frame["profit_factor"] > 1.0),
                "max_slippage_bps_with_calmar_above_0": _max_slippage(group, lambda frame: frame["calmar"] > 0.0),
            }
        )
    result = pd.DataFrame(rows)
    if result.empty:
        return result
    return result.sort_values(["config_name", "fee_bps"]).reset_index(drop=True)


def _summary_lines(report: pd.DataFrame) -> list[str]:
    lines = [
        "# Slippage Breakeven",
        "",
    ]
    if report.empty:
        lines.append("No slippage breakeven rows were produced.")
        lines.extend(["", "## Mark Price Limitation", "", MARK_PRICE_WARNING])
        return lines

    grouped = report.groupby("config_name")
    max_tested_slippage = float(
        pd.concat(
            [
                report["max_slippage_bps_with_positive_CAGR"].dropna(),
                report["max_slippage_bps_with_positive_Sharpe"].dropna(),
            ]
        ).max()
    )
    for config_name, group in grouped:
        cagr_buffer = group["max_slippage_bps_with_positive_CAGR"].dropna()
        sharpe_buffer = group["max_slippage_bps_with_positive_Sharpe"].dropna()
        cagr_median = cagr_buffer.median() if not cagr_buffer.empty else "n/a"
        sharpe_median = sharpe_buffer.median() if not sharpe_buffer.empty else "n/a"
        cagr_text = (
            f"{cagr_median} bps (not reached within tested grid)"
            if cagr_median != "n/a" and float(cagr_median) >= max_tested_slippage
            else f"{cagr_median} bps"
        )
        sharpe_text = (
            f"{sharpe_median} bps (not reached within tested grid)"
            if sharpe_median != "n/a" and float(sharpe_median) >= max_tested_slippage
            else f"{sharpe_median} bps"
        )
        lines.append(
            f"- `{config_name}` median CAGR break-even slippage: `{cagr_text}`."
        )
        lines.append(
            f"  `{config_name}` median Sharpe break-even slippage: `{sharpe_text}`."
        )

    if {"baseline", "defensive_combo"}.issubset(set(report["config_name"].unique().tolist())):
        baseline_med = float(
            report[report["config_name"] == "baseline"]["max_slippage_bps_with_positive_CAGR"].dropna().median()
        )
        defensive_med = float(
            report[report["config_name"] == "defensive_combo"]["max_slippage_bps_with_positive_CAGR"].dropna().median()
        )
        if defensive_med > baseline_med:
            lines.append(f"- Defensive has higher slippage cushion by `{defensive_med - baseline_med:.1f}` bps.")
        elif defensive_med < baseline_med:
            lines.append(f"- Baseline has higher slippage cushion by `{baseline_med - defensive_med:.1f}` bps.")
        else:
            lines.append("- Baseline and defensive have similar slippage cushion on median CAGR break-even.")

    lines.extend(
        [
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def run_slippage_breakeven(stress_path: Path, output_dir: Path | None = None) -> Path:
    stress_summary = pd.read_csv(stress_path)
    report = build_slippage_breakeven(stress_summary)
    destination = output_dir or (stress_path.parent / "slippage_breakeven")
    destination.mkdir(parents=True, exist_ok=True)
    report.to_csv(destination / "slippage_breakeven.csv", index=False)
    write_markdown(destination / "summary.md", _summary_lines(report))
    return destination / "slippage_breakeven.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Find slippage break-even points from execution stress summary")
    parser.add_argument("--stress", required=True)
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    output_path = run_slippage_breakeven(Path(args.stress), output_dir=output_dir)
    print(f"Slippage breakeven report saved to {output_path}")


if __name__ == "__main__":
    main()
