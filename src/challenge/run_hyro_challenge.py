from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.backtest.run_backtest import execute_backtest, load_config_payload
from src.challenge.hyro import HyroChallengeRules, evaluate_hyro_two_step
from src.reports.common import write_markdown


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return payload or {}


def _load_run_artifacts(run_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    equity_path = run_dir / "equity_curve.csv"
    trades_path = run_dir / "trades.csv"
    if not equity_path.exists():
        raise FileNotFoundError(f"Missing equity curve: {equity_path}")
    if not trades_path.exists():
        raise FileNotFoundError(f"Missing trades: {trades_path}")
    equity = pd.read_csv(equity_path)
    trades = pd.read_csv(trades_path)
    return equity, trades


def _build_summary_lines(
    *,
    challenge_name: str,
    base_run_dir: Path,
    summary: dict[str, Any],
    phases: pd.DataFrame,
) -> list[str]:
    lines = [
        f"# {challenge_name}",
        "",
        f"- Base run: `{base_run_dir}`",
        f"- Challenge passed: `{summary['challenge_passed']}`",
        f"- Completed phases: `{summary['phases_completed']}/{summary['phases_total']}`",
    ]
    if not summary["challenge_passed"]:
        lines.append(f"- Failed phase: `{summary.get('failed_phase')}`")
        lines.append(f"- Fail reason: `{summary.get('fail_reason')}`")
    lines.extend(["", "## Phase Diagnostics", ""])

    if phases.empty:
        lines.append("- No phase rows were produced.")
        return lines

    for _, row in phases.iterrows():
        status = "passed" if bool(row["passed"]) else "failed"
        lines.append(
            f"- `{row['phase']}` `{status}`: final `{row['final_balance']:.2f}`, min `{row['min_balance']:.2f}`, "
            f"qualified days `{int(row['qualified_trading_days'])}/{int(row['required_trading_days'])}`, "
            f"max risk seen `{row['max_risk_pct_seen']:.2%}`, fail_reason `{row.get('fail_reason', '')}`"
        )
    return lines


def run_hyro_challenge(
    *,
    challenge_config_path: Path,
    source_run: Path | None = None,
    run_root: str = "runs",
) -> Path:
    challenge_payload = _read_yaml(challenge_config_path)
    rules = HyroChallengeRules.from_dict(challenge_payload)

    if source_run is not None:
        base_run_dir = source_run
    else:
        base_config_path = challenge_payload.get("base_config")
        if not base_config_path:
            raise ValueError("Challenge config must define base_config when --run is not provided.")
        base_payload = load_config_payload(Path(base_config_path))
        _, base_run_dir = execute_backtest(base_payload, run_root=run_root)

    equity_curve, trades = _load_run_artifacts(base_run_dir)
    phases, summary, trade_risk = evaluate_hyro_two_step(
        equity_curve=equity_curve,
        trades=trades,
        rules=rules,
    )

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_name = challenge_payload.get("report", {}).get("output_name", f"hyro_challenge_{challenge_config_path.stem}")
    output_dir = Path(run_root) / f"{timestamp}_{output_name}"
    output_dir.mkdir(parents=True, exist_ok=False)

    phases.to_csv(output_dir / "phase_results.csv", index=False)
    trade_risk.to_csv(output_dir / "trade_risk_checks.csv", index=False)

    summary_payload = {
        **summary,
        "challenge_rules": rules.to_dict(),
        "base_run_dir": str(base_run_dir),
    }
    with (output_dir / "challenge_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary_payload, handle, indent=2, sort_keys=True)

    with (output_dir / "config.snapshot.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(challenge_payload, handle, sort_keys=False)

    write_markdown(
        output_dir / "summary.md",
        _build_summary_lines(
            challenge_name=rules.name,
            base_run_dir=base_run_dir,
            summary=summary,
            phases=phases,
        ),
    )
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run HyroTrader challenge simulation on backtest artifacts")
    parser.add_argument("--config", default="configs/challenges/btc_bybit_hyro_5k_two_step.yaml")
    parser.add_argument("--run", help="Existing backtest run dir. If omitted, base_config from challenge config is executed.")
    parser.add_argument("--run-root", default="runs")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = run_hyro_challenge(
        challenge_config_path=Path(args.config),
        source_run=Path(args.run) if args.run else None,
        run_root=args.run_root,
    )
    print(f"Challenge artifacts saved to {output_dir}")


if __name__ == "__main__":
    main()
