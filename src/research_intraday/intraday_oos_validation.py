from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.research.common import apply_overrides
from src.research_intraday.run_intraday_strategy import run_intraday_strategy_payload


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return payload or {}


def _oos_periods() -> list[tuple[str, str, str | None]]:
    return [
        ("oos_2025", "2025-01-01", "2025-12-31"),
        ("oos_2026", "2026-01-01", None),
        ("full_available", "2020-03-25", None),
    ]


def _candidate_pass(metrics: dict[str, Any]) -> bool:
    if bool(metrics.get("total_dd_stop_triggered", False)):
        return False
    if int(metrics.get("daily_dd_stop_count", 0)) > 0:
        return False
    if float(metrics.get("profit_factor", 0.0) or 0.0) <= 1.1:
        return False
    if float(metrics.get("max_drawdown_pct", 0.0) or 0.0) <= -8.0:
        return False
    if float(metrics.get("max_daily_drawdown_pct", 0.0) or 0.0) <= -4.0:
        return False
    return True


def run_oos_validation(ranking_path: Path, top: int, run_root: str = "runs/intraday_oos") -> Path:
    ranking = pd.read_csv(ranking_path)
    if ranking.empty:
        raise ValueError("Ranking file is empty")
    candidates = ranking[ranking["rejected"] == False].head(top)  # noqa: E712
    if candidates.empty:
        candidates = ranking.head(top)

    output_dir = ranking_path.parent
    rows: list[dict[str, Any]] = []
    for _, candidate in candidates.iterrows():
        base_config_path = Path(str(candidate["base_config_path"]))
        base_payload = _load_yaml(base_config_path)
        overrides = {}
        strategy_params = candidate.get("all_strategy_params")
        if isinstance(strategy_params, str) and strategy_params.strip():
            try:
                parsed = json.loads(strategy_params)
                for key, value in parsed.items():
                    overrides[f"strategy.{key}"] = value
            except json.JSONDecodeError:
                pass
        if pd.notna(candidate.get("risk_per_trade_pct")):
            overrides["portfolio.risk_per_trade_pct"] = float(candidate["risk_per_trade_pct"])
        if pd.notna(candidate.get("slippage_bps")):
            overrides["execution.slippage_bps"] = float(candidate["slippage_bps"])

        candidate_payload = apply_overrides(base_payload, overrides)
        candidate_id = str(candidate.get("combo_id", "unknown"))
        candidate_pass_flags: list[bool] = []
        candidate_targets: list[bool] = []
        for period_name, start, end in _oos_periods():
            payload = apply_overrides(candidate_payload, {"data.start": start, "data.end": end})
            payload.setdefault("report", {})
            payload["report"]["save_plots"] = False
            run_dir, metrics = run_intraday_strategy_payload(payload, run_root=run_root)
            passed = _candidate_pass(metrics)
            candidate_pass_flags.append(passed)
            candidate_targets.append(bool(metrics.get("target_reached", False)))
            rows.append(
                {
                    "candidate_id": candidate_id,
                    "strategy_name": metrics.get("strategy_name"),
                    "period": period_name,
                    "total_return_pct": metrics.get("total_return_pct"),
                    "target_reached": metrics.get("target_reached"),
                    "days_to_reach_10pct_profit_target": metrics.get("days_to_reach_10pct_profit_target"),
                    "profit_factor": metrics.get("profit_factor"),
                    "max_drawdown_pct": metrics.get("max_drawdown_pct"),
                    "max_daily_drawdown_pct": metrics.get("max_daily_drawdown_pct"),
                    "sharpe_ratio": metrics.get("sharpe_ratio"),
                    "number_of_trades": metrics.get("number_of_trades"),
                    "daily_dd_stop_count": metrics.get("daily_dd_stop_count"),
                    "total_dd_stop_triggered": metrics.get("total_dd_stop_triggered"),
                    "candidate_passed_oos": passed,
                    "run_dir": str(run_dir),
                }
            )
        candidate_passed_any_target = any(candidate_targets)
        candidate_passed_all_risk = all(candidate_pass_flags)
        for row in rows:
            if row["candidate_id"] == candidate_id:
                row["candidate_passed_oos"] = bool(candidate_passed_all_risk and candidate_passed_any_target)

    result = pd.DataFrame(rows)
    result.to_csv(output_dir / "oos_validation.csv", index=False)
    summary_lines = [
        "# Intraday OOS Validation",
        "",
        f"- Candidates evaluated: `{result['candidate_id'].nunique() if not result.empty else 0}`",
        f"- Rows: `{len(result)}`",
        f"- Candidate passes: `{int(result.groupby('candidate_id')['candidate_passed_oos'].max().sum()) if not result.empty else 0}`",
        "",
        f"Artifacts: `{output_dir}`",
    ]
    (output_dir / "summary.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run intraday out-of-sample validation from ranking")
    parser.add_argument("--ranking", required=True)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--run-root", default="runs/intraday_oos")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output = run_oos_validation(Path(args.ranking), top=args.top, run_root=args.run_root)
    print(f"OOS validation saved to {output}")


if __name__ == "__main__":
    main()
