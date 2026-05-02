from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.common import MARK_PRICE_WARNING, load_json_file, write_markdown


DECISION_RESEARCH_ONLY = "research_only"
DECISION_PAPER_CANDIDATE = "paper_candidate"
DECISION_PAPER_CANDIDATE_WITH_CAUTION = "paper_candidate_with_caution"
DECISION_REJECTED = "rejected_for_paper"


def _float_or_none(value: Any) -> float | None:
    if value is None:
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    if pd.isna(parsed):
        return None
    return parsed


def _load_run_metrics(run_dir: Path) -> dict[str, Any]:
    metrics_path = run_dir / "metrics.json"
    if not metrics_path.exists():
        return {}
    return load_json_file(metrics_path)


def _load_liquidation_touches(run_dir: Path) -> int | None:
    summary_path = run_dir / "liquidation_safety_summary.json"
    if not summary_path.exists():
        return None
    payload = load_json_file(summary_path)
    value = payload.get("trades_that_would_touch_liquidation_approx")
    return int(value) if value is not None else None


def _normalize_stress_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(
        columns={
            "execution.taker_fee_bps": "fee_bps",
            "execution.slippage_bps": "slippage_bps",
        }
    )


def _pick_baseline_stress_rows(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "config_name" not in df.columns:
        return pd.DataFrame()
    baseline = df[df["config_name"].astype(str).str.contains("baseline", case=False, regex=False)]
    if not baseline.empty:
        return baseline
    first_name = sorted(df["config_name"].astype(str).unique().tolist())[0]
    return df[df["config_name"] == first_name]


def _slippage_10_not_catastrophic(rows: pd.DataFrame) -> tuple[bool | None, dict[str, Any]]:
    subset = rows[rows["slippage_bps"] >= 10.0]
    if subset.empty:
        return None, {}
    median_cagr = float(subset["cagr"].median()) if "cagr" in subset.columns else None
    worst_drawdown = float(subset["max_drawdown"].min()) if "max_drawdown" in subset.columns else None
    median_profit_factor = float(subset["profit_factor"].median()) if "profit_factor" in subset.columns else None
    non_catastrophic = True
    if median_cagr is not None and median_cagr < -0.10:
        non_catastrophic = False
    if worst_drawdown is not None and worst_drawdown <= -0.70:
        non_catastrophic = False
    if median_profit_factor is not None and median_profit_factor < 0.80:
        non_catastrophic = False
    return non_catastrophic, {
        "median_cagr": median_cagr,
        "worst_max_drawdown": worst_drawdown,
        "median_profit_factor": median_profit_factor,
    }


def build_candidate_decision(
    *,
    baseline_metrics: dict[str, Any],
    mark_metrics: dict[str, Any],
    liquidation_touches: int | None,
    execution_stress: pd.DataFrame | None,
    slippage_breakeven: pd.DataFrame | None,
    strict_mark_coverage_required: bool = False,
) -> dict[str, Any]:
    required_baseline = all(
        key in baseline_metrics for key in ("cagr", "sharpe", "max_drawdown", "total_return")
    )
    required_mark = "total_return" in mark_metrics
    if not required_baseline or not required_mark or execution_stress is None or slippage_breakeven is None:
        return {
            "status": DECISION_RESEARCH_ONLY,
            "reason": "Missing required inputs for paper-candidate gate checks.",
            "checks": {},
            "strict_mark_coverage_required": bool(strict_mark_coverage_required),
            "strict_mark_coverage_passed": None,
            "mark_fallback_bars": _float_or_none(mark_metrics.get("mark_fallback_bars")),
            "candidate_status_before_strict": DECISION_RESEARCH_ONLY,
            "candidate_status_after_strict": DECISION_RESEARCH_ONLY,
        }

    stress = _normalize_stress_columns(execution_stress.copy())
    baseline_stress = _pick_baseline_stress_rows(stress)
    slippage_10_ok, slippage_10_stats = _slippage_10_not_catastrophic(baseline_stress)
    if slippage_10_ok is None:
        return {
            "status": DECISION_RESEARCH_ONLY,
            "reason": "No slippage >= 10 bps rows in execution stress summary.",
            "checks": {},
            "strict_mark_coverage_required": bool(strict_mark_coverage_required),
            "strict_mark_coverage_passed": None,
            "mark_fallback_bars": _float_or_none(mark_metrics.get("mark_fallback_bars")),
            "candidate_status_before_strict": DECISION_RESEARCH_ONLY,
            "candidate_status_after_strict": DECISION_RESEARCH_ONLY,
        }

    baseline_return = float(baseline_metrics["total_return"])
    mark_return = float(mark_metrics["total_return"])
    mark_reduction_ratio = None
    mark_reduction_check = True
    if baseline_return > 0.0:
        mark_reduction_ratio = (baseline_return - mark_return) / baseline_return
        mark_reduction_check = mark_reduction_ratio <= 0.30
    elif baseline_return < 0.0:
        mark_reduction_ratio = (mark_return - baseline_return) / abs(baseline_return)
        mark_reduction_check = mark_reduction_ratio >= -0.30

    breakeven = slippage_breakeven.copy()
    breakeven = breakeven.rename(columns={"max_slippage_bps_with_positive_CAGR": "slippage_cagr_cap"})
    baseline_break = breakeven[breakeven["config_name"].astype(str).str.contains("baseline", case=False, regex=False)]
    slippage_breakeven_ok = False
    if not baseline_break.empty:
        slippage_breakeven_ok = bool((baseline_break["slippage_cagr_cap"].fillna(-1.0) >= 10.0).any())

    touches = liquidation_touches if liquidation_touches is not None else 0
    checks = {
        "realistic_costs_cagr_positive": float(baseline_metrics["cagr"]) > 0.0,
        "realistic_costs_sharpe_above_0_5": float(baseline_metrics["sharpe"]) > 0.5,
        "max_drawdown_better_than_minus_50pct": float(baseline_metrics["max_drawdown"]) > -0.50,
        "mark_replay_return_reduction_within_30pct": mark_reduction_check,
        "slippage_10bps_not_catastrophic": bool(slippage_10_ok),
        "no_liquidation_touches_approx": touches == 0,
        "slippage_breakeven_at_least_10bps": slippage_breakeven_ok,
    }
    failed = [name for name, ok in checks.items() if not ok]

    if not failed:
        status_before_strict = DECISION_PAPER_CANDIDATE
    elif len(failed) <= 2 and checks["realistic_costs_cagr_positive"] and checks["realistic_costs_sharpe_above_0_5"]:
        status_before_strict = DECISION_PAPER_CANDIDATE_WITH_CAUTION
    else:
        status_before_strict = DECISION_REJECTED

    mark_fallback_bars = _float_or_none(mark_metrics.get("mark_fallback_bars"))
    if mark_fallback_bars is None:
        mark_fallback_bars = 0.0
    strict_mark_coverage_passed = mark_fallback_bars <= 0.0
    status_after_strict = status_before_strict
    if strict_mark_coverage_required and not strict_mark_coverage_passed and status_after_strict == DECISION_PAPER_CANDIDATE:
        status_after_strict = DECISION_PAPER_CANDIDATE_WITH_CAUTION

    return {
        "status": status_after_strict,
        "checks": checks,
        "failed_checks": failed,
        "baseline_metrics": {
            "total_return": float(baseline_metrics["total_return"]),
            "cagr": float(baseline_metrics["cagr"]),
            "sharpe": float(baseline_metrics["sharpe"]),
            "max_drawdown": float(baseline_metrics["max_drawdown"]),
        },
        "mark_metrics": {
            "total_return": mark_return,
            "cagr": _float_or_none(mark_metrics.get("cagr")),
            "sharpe": _float_or_none(mark_metrics.get("sharpe")),
            "max_drawdown": _float_or_none(mark_metrics.get("max_drawdown")),
            "requested_start": mark_metrics.get("requested_start"),
            "effective_start": mark_metrics.get("effective_start"),
        },
        "mark_replay_return_reduction_ratio": mark_reduction_ratio,
        "slippage_10bps_stats": slippage_10_stats,
        "liquidation_touches_approx": touches,
        "mark_fallback_bars": mark_fallback_bars,
        "strict_mark_coverage_required": bool(strict_mark_coverage_required),
        "strict_mark_coverage_passed": bool(strict_mark_coverage_passed),
        "candidate_status_before_strict": status_before_strict,
        "candidate_status_after_strict": status_after_strict,
    }


def _summary_lines(decision: dict[str, Any]) -> list[str]:
    status = decision.get("status", DECISION_RESEARCH_ONLY)
    lines = [
        "# Candidate Decision",
        "",
        f"- Status: `{status}`",
    ]
    if "candidate_status_before_strict" in decision:
        lines.append(f"- Candidate status before strict coverage rule: `{decision.get('candidate_status_before_strict')}`")
        lines.append(f"- Candidate status after strict coverage rule: `{decision.get('candidate_status_after_strict')}`")
        lines.append(f"- Strict mark coverage required: `{decision.get('strict_mark_coverage_required')}`")
        lines.append(f"- Strict mark coverage passed: `{decision.get('strict_mark_coverage_passed')}`")
        lines.append(f"- Mark fallback bars: `{decision.get('mark_fallback_bars')}`")
    if decision.get("reason"):
        lines.append(f"- Reason: {decision['reason']}")
    checks = decision.get("checks", {})
    if checks:
        lines.append("")
        lines.append("## Gate Checks")
        lines.append("")
        for name, passed in checks.items():
            lines.append(f"- `{name}`: `{passed}`")
        failed = decision.get("failed_checks", [])
        lines.append("")
        if failed:
            lines.append(f"Failed checks: `{', '.join(failed)}`")
        else:
            lines.append("All checks passed.")
    lines.extend(
        [
            "",
            "This framework remains research and paper-preparation only. It does not implement live trading.",
            "",
            "## Mark Price Limitation",
            "",
            MARK_PRICE_WARNING,
        ]
    )
    return lines


def run_candidate_decision(
    *,
    baseline_run: Path,
    mark_run: Path,
    execution_stress_path: Path | None,
    slippage_breakeven_path: Path | None,
    strict_mark_coverage_required: bool = False,
    output_dir: Path | None = None,
) -> Path:
    baseline_metrics = _load_run_metrics(baseline_run)
    mark_metrics = _load_run_metrics(mark_run)
    liquidation_touches = _load_liquidation_touches(mark_run)
    execution_stress = pd.read_csv(execution_stress_path) if execution_stress_path and execution_stress_path.exists() else None
    slippage_breakeven = (
        pd.read_csv(slippage_breakeven_path) if slippage_breakeven_path and slippage_breakeven_path.exists() else None
    )
    decision = build_candidate_decision(
        baseline_metrics=baseline_metrics,
        mark_metrics=mark_metrics,
        liquidation_touches=liquidation_touches,
        execution_stress=execution_stress,
        slippage_breakeven=slippage_breakeven,
        strict_mark_coverage_required=strict_mark_coverage_required,
    )

    destination = output_dir or mark_run / "candidate_decision"
    destination.mkdir(parents=True, exist_ok=True)
    json_name = "candidate_decision_strict.json" if strict_mark_coverage_required else "candidate_decision.json"
    md_name = "candidate_decision_strict.md" if strict_mark_coverage_required else "candidate_decision_summary.md"
    with (destination / json_name).open("w", encoding="utf-8") as handle:
        json.dump(decision, handle, indent=2, sort_keys=True)
    write_markdown(destination / md_name, _summary_lines(decision))
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build realistic candidate decision summary for paper readiness gates")
    parser.add_argument("--baseline-run", required=True)
    parser.add_argument("--mark-run", required=True)
    parser.add_argument("--execution-stress")
    parser.add_argument("--slippage-breakeven")
    parser.add_argument("--strict-mark-coverage-required", default="false")
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    execution_stress_path = Path(args.execution_stress) if args.execution_stress else None
    slippage_breakeven_path = Path(args.slippage_breakeven) if args.slippage_breakeven else None
    strict_required = str(args.strict_mark_coverage_required).strip().lower() in {"1", "true", "yes", "y"}
    destination = run_candidate_decision(
        baseline_run=Path(args.baseline_run),
        mark_run=Path(args.mark_run),
        execution_stress_path=execution_stress_path,
        slippage_breakeven_path=slippage_breakeven_path,
        strict_mark_coverage_required=strict_required,
        output_dir=output_dir,
    )
    print(f"Candidate decision artifacts saved to {destination}")


if __name__ == "__main__":
    main()
