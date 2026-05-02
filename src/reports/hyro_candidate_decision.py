from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.common import write_markdown


STATUS_RESEARCH_ONLY = "research_only"
STATUS_CAUTION = "challenge_candidate_with_caution"
STATUS_CANDIDATE = "challenge_candidate"
STATUS_REJECTED = "rejected_for_challenge"


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _jsonable(value: Any) -> Any:
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:  # noqa: BLE001
            return value
    return value


def build_hyro_candidate_decision(
    *,
    summary: dict[str, Any],
    breaches: pd.DataFrame | None,
    stress: pd.DataFrame | None,
    sweep: pd.DataFrame | None = None,
) -> dict[str, Any]:
    if summary:
        candidates = pd.DataFrame([summary])
    elif sweep is not None and not sweep.empty:
        candidates = sweep.copy()
    else:
        return {
            "status": STATUS_RESEARCH_ONLY,
            "reason": "Missing hyro_summary.json and sweep_results.csv",
        }

    if "full_two_step_pass_rate" not in candidates.columns:
        candidates["full_two_step_pass_rate"] = 0.0
    if "rule_breach_rate" not in candidates.columns:
        candidates["rule_breach_rate"] = 1.0
    if "daily_dd_breach_rate" not in candidates.columns:
        candidates["daily_dd_breach_rate"] = 0.0
    if "max_loss_breach_rate" not in candidates.columns:
        candidates["max_loss_breach_rate"] = 0.0
    if "median_max_daily_dd_usage_pct" not in candidates.columns:
        candidates["median_max_daily_dd_usage_pct"] = pd.NA
    if "median_max_loss_usage_pct" not in candidates.columns:
        candidates["median_max_loss_usage_pct"] = pd.NA
    if "position_risk_breach_rate" not in candidates.columns:
        candidates["position_risk_breach_rate"] = 0.0
    if "stop_loss_violation_rate" not in candidates.columns:
        candidates["stop_loss_violation_rate"] = 0.0

    score = (
        pd.to_numeric(candidates["full_two_step_pass_rate"], errors="coerce").fillna(0.0) * 100.0
        - pd.to_numeric(candidates["rule_breach_rate"], errors="coerce").fillna(0.0) * 100.0
    )
    best_index = int(score.idxmax())
    best = candidates.loc[best_index]

    pass_rate = float(best.get("full_two_step_pass_rate", 0.0))
    breach_rate = float(best.get("rule_breach_rate", 1.0))
    daily_dd_breach_rate = float(best.get("daily_dd_breach_rate", 0.0))
    max_loss_breach_rate = float(best.get("max_loss_breach_rate", 0.0))
    median_dd_usage = best.get("median_max_daily_dd_usage_pct")
    median_loss_usage = best.get("median_max_loss_usage_pct")
    median_dd_usage = float(median_dd_usage) if median_dd_usage is not None and pd.notna(median_dd_usage) else None
    median_loss_usage = float(median_loss_usage) if median_loss_usage is not None and pd.notna(median_loss_usage) else None

    stop_or_risk_violations = 0
    if breaches is not None and not breaches.empty and "rule" in breaches.columns:
        mask = breaches["rule"].isin(["mandatory_stop_loss_breach", "max_risk_per_position_breach"])
        stop_or_risk_violations = int(mask.sum())
    else:
        stop_or_risk_violations = int(
            (float(best.get("position_risk_breach_rate", 0.0)) > 0.0)
            or (float(best.get("stop_loss_violation_rate", 0.0)) > 0.0)
        )

    passes_5bps = None
    passes_10bps = None
    passes_20bps = None
    if stress is not None and not stress.empty:
        slip_col = "execution.slippage_bps" if "execution.slippage_bps" in stress.columns else ("slippage_bps" if "slippage_bps" in stress.columns else None)
        if slip_col and "full_two_step_pass_rate" in stress.columns:
            s5 = stress[stress[slip_col] >= 5.0]
            s10 = stress[stress[slip_col] >= 10.0]
            s20 = stress[stress[slip_col] >= 20.0]
            if not s5.empty:
                passes_5bps = bool((s5["full_two_step_pass_rate"] > 0.0).any())
            if not s10.empty:
                passes_10bps = bool((s10["full_two_step_pass_rate"] > 0.0).any())
            if not s20.empty:
                passes_20bps = bool((s20["full_two_step_pass_rate"] > 0.0).any())
    elif sweep is not None and not sweep.empty and "slippage_bps" in sweep.columns:
        s5 = sweep[sweep["slippage_bps"] >= 5.0]
        s10 = sweep[sweep["slippage_bps"] >= 10.0]
        s20 = sweep[sweep["slippage_bps"] >= 20.0]
        if "full_two_step_pass_rate" in sweep.columns:
            if not s5.empty:
                passes_5bps = bool((s5["full_two_step_pass_rate"] > 0.0).any())
            if not s10.empty:
                passes_10bps = bool((s10["full_two_step_pass_rate"] > 0.0).any())
            if not s20.empty:
                passes_20bps = bool((s20["full_two_step_pass_rate"] > 0.0).any())

    status = STATUS_RESEARCH_ONLY
    reason = "Insufficient evidence for challenge candidacy."
    recommended_action = "continue_research"

    if breach_rate > 0.15 or daily_dd_breach_rate > 0.10 or max_loss_breach_rate > 0.10 or stop_or_risk_violations > 0:
        status = STATUS_REJECTED
        reason = "Rule breach frequency or hard stop/risk violations too high."
        recommended_action = "do_not_buy_challenge"
    else:
        strict_gate = (
            pass_rate >= 0.15
            and breach_rate <= 0.10
            and daily_dd_breach_rate <= 0.05
            and max_loss_breach_rate <= 0.05
            and (median_dd_usage is not None and median_dd_usage <= 0.70)
            and (median_loss_usage is not None and median_loss_usage <= 0.50)
            and (passes_10bps is True)
            and stop_or_risk_violations == 0
        )
        caution_gate = (
            pass_rate >= 0.05
            and breach_rate <= 0.15
            and (passes_5bps is True)
            and (passes_10bps is False or passes_10bps is None)
            and stop_or_risk_violations == 0
        )
        if strict_gate:
            status = STATUS_CANDIDATE
            reason = "Pass-rate and safety gates satisfied under 10 bps slippage."
            recommended_action = "challenge_candidate_with_caution"
        elif caution_gate:
            status = STATUS_CAUTION
            reason = "Non-trivial pass-rate but weak stressed-slippage robustness."
            recommended_action = "test_shadow_only"
        else:
            status = STATUS_RESEARCH_ONLY
            reason = "Pass-rate or safety gates not met."
            recommended_action = "continue_research"
    if pass_rate <= 0.0:
        recommended_action = "do_not_buy_challenge"

    decision = {
        "status": status,
        "reason": reason,
        "full_two_step_pass_rate": pass_rate,
        "best_full_pass_rate": pass_rate,
        "best_config_id": best.get("combo_id", "single_run"),
        "best_risk_per_trade_pct": best.get("risk_per_trade_pct"),
        "best_timeframe": best.get("data.signal_timeframe", best.get("signal_timeframe", best.get("timeframe", "4h"))),
        "best_window_months": best.get("window_months"),
        "best_rule_breach_rate": breach_rate,
        "rule_breach_rate": breach_rate,
        "daily_dd_breach_rate": daily_dd_breach_rate,
        "max_loss_breach_rate": max_loss_breach_rate,
        "median_max_daily_dd_usage_pct": median_dd_usage,
        "median_max_loss_usage_pct": median_loss_usage,
        "stop_or_risk_violations": stop_or_risk_violations,
        "passes_10bps_slippage": passes_10bps,
        "passes_20bps_slippage": passes_20bps,
        "passes_5bps_slippage": passes_5bps,
        "recommended_action": recommended_action,
    }
    return {key: _jsonable(value) for key, value in decision.items()}


def _summary_lines(decision: dict[str, Any], run_dir: Path) -> list[str]:
    return [
        "# Hyro Candidate Decision",
        "",
        f"- Run: `{run_dir}`",
        f"- Status: `{decision.get('status')}`",
        f"- Reason: `{decision.get('reason')}`",
        f"- Full two-step pass rate: `{decision.get('full_two_step_pass_rate')}`",
        f"- Rule breach rate: `{decision.get('rule_breach_rate')}`",
        f"- Daily DD breach rate: `{decision.get('daily_dd_breach_rate')}`",
        f"- Max loss breach rate: `{decision.get('max_loss_breach_rate')}`",
        f"- Median max daily DD usage: `{decision.get('median_max_daily_dd_usage_pct')}`",
        f"- Median max loss usage: `{decision.get('median_max_loss_usage_pct')}`",
        f"- Stop/risk violations: `{decision.get('stop_or_risk_violations')}`",
        f"- Passes 5bps slippage gate: `{decision.get('passes_5bps_slippage')}`",
        f"- Passes 10bps slippage gate: `{decision.get('passes_10bps_slippage')}`",
        f"- Passes 20bps slippage gate: `{decision.get('passes_20bps_slippage')}`",
        f"- Recommended action: `{decision.get('recommended_action')}`",
    ]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build Hyro challenge candidate decision report")
    parser.add_argument("--run", required=True, help="Path to runs/hyrotrader/<run_dir>")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_dir = Path(args.run)
    summary = _load_json(run_dir / "hyro_summary.json")
    breaches = pd.read_csv(run_dir / "rule_breaches.csv") if (run_dir / "rule_breaches.csv").exists() else None
    stress = pd.read_csv(run_dir / "hyro_execution_stress_summary.csv") if (run_dir / "hyro_execution_stress_summary.csv").exists() else None
    sweep = pd.read_csv(run_dir / "sweep_results.csv") if (run_dir / "sweep_results.csv").exists() else None
    decision = build_hyro_candidate_decision(summary=summary, breaches=breaches, stress=stress, sweep=sweep)

    with (run_dir / "hyro_candidate_decision.json").open("w", encoding="utf-8") as handle:
        json.dump(decision, handle, indent=2, sort_keys=True)
    write_markdown(run_dir / "hyro_candidate_decision.md", _summary_lines(decision, run_dir))
    print(f"Saved candidate decision to {run_dir}")


if __name__ == "__main__":
    main()
