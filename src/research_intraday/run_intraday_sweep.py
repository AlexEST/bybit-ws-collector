from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.research.common import apply_overrides, iter_grid
from src.research_intraday.run_intraday_strategy import run_intraday_strategy_payload


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return payload or {}


def _top_tables(results: pd.DataFrame, output_dir: Path) -> None:
    results.sort_values(["target_reached", "days_to_reach_10pct_profit_target"], ascending=[False, True]).head(20).to_csv(
        output_dir / "top_by_target.csv",
        index=False,
    )
    results.sort_values("profit_factor", ascending=False).head(20).to_csv(output_dir / "top_by_profit_factor.csv", index=False)
    results.sort_values("sharpe_ratio", ascending=False).head(20).to_csv(output_dir / "top_by_sharpe.csv", index=False)
    results.sort_values("max_drawdown_pct", ascending=False).head(20).to_csv(output_dir / "top_by_drawdown.csv", index=False)


def _summary_lines(results: pd.DataFrame, output_dir: Path) -> list[str]:
    if results.empty:
        return ["# Intraday Sweep Summary", "", "No sweep rows produced.", "", f"Artifacts: `{output_dir}`"]
    target_hits = int(results["target_reached"].sum())
    robust = results[
        (results["target_reached"] == True)  # noqa: E712
        & (results["profit_factor"] > 1.2)
        & (results["max_drawdown_pct"] > -8.0)
        & (results["max_daily_drawdown_pct"] > -4.0)
        & (results["daily_dd_stop_count"] == 0)
        & (results["total_dd_stop_triggered"] == False)  # noqa: E712
    ]
    best = results.sort_values("total_return_pct", ascending=False).iloc[0]
    lines = [
        "# Intraday Sweep Summary",
        "",
        f"- Strategy: `{best['strategy_name']}`",
        f"- Combos executed: `{len(results)}`",
        f"- Target reached combos: `{target_hits}`",
        f"- Robust candidates: `{len(robust)}`",
        f"- Best total return: `{best['total_return_pct']:.2f}%` (combo `{best['combo_id']}`)",
        "",
        f"Artifacts: `{output_dir}`",
    ]
    return lines


def run_intraday_sweep(config_path: Path, run_root: str = "runs/intraday_sweeps") -> Path:
    sweep_cfg = _load_yaml(config_path)
    base_config_path = Path(sweep_cfg["base_config"])
    base_payload = _load_yaml(base_config_path)
    grid = sweep_cfg["grid"]
    combos = iter_grid(grid)
    max_combos_cfg = sweep_cfg.get("max_combos")
    if max_combos_cfg is not None:
        combos = combos[: int(max_combos_cfg)]

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    strategy_name = str(base_payload.get("strategy", {}).get("name", "intraday"))
    output_dir = Path(run_root) / f"{timestamp}_{strategy_name}"
    output_dir.mkdir(parents=True, exist_ok=False)
    combo_root = output_dir / "combo_runs"
    combo_root.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    for idx, overrides in enumerate(combos, start=1):
        combo_id = f"combo_{idx:04d}"
        payload = apply_overrides(base_payload, overrides)
        payload.setdefault("report", {})
        payload["report"] = dict(payload["report"])
        payload["report"]["save_plots"] = False
        payload["report"]["save_equity"] = True
        payload["report"]["save_trades"] = True
        try:
            run_dir, metrics = run_intraday_strategy_payload(payload, run_root=str(combo_root))
            row = {
                "combo_id": combo_id,
                "strategy_name": metrics.get("strategy_name", strategy_name),
                "total_return_pct": metrics["total_return_pct"],
                "win_rate_pct": metrics["win_rate_pct"],
                "profit_factor": metrics["profit_factor"],
                "max_drawdown_pct": metrics["max_drawdown_pct"],
                "max_daily_drawdown_pct": metrics["max_daily_drawdown_pct"],
                "average_rr_achieved": metrics["average_rr_achieved"],
                "number_of_trades": metrics["number_of_trades"],
                "sharpe_ratio": metrics["sharpe_ratio"],
                "days_to_reach_10pct_profit_target": metrics["days_to_reach_10pct_profit_target"],
                "target_reached": metrics["target_reached"],
                "daily_dd_stop_count": metrics["daily_dd_stop_count"],
                "total_dd_stop_triggered": metrics["total_dd_stop_triggered"],
                "fees_total": metrics["fees_total"],
                "risk_per_trade_pct": payload.get("risk", {}).get("risk_per_trade_pct", payload.get("portfolio", {}).get("risk_per_trade_pct")),
                "slippage_bps": payload.get("execution", {}).get("slippage_bps"),
                "all_strategy_params": json.dumps(payload.get("strategy", {}), sort_keys=True),
                "base_config_path": str(base_config_path),
                "run_dir": str(run_dir),
            }
            rows.append(row | overrides)
        except Exception as exc:  # noqa: BLE001
            rows.append(
                {
                    "combo_id": combo_id,
                    "strategy_name": strategy_name,
                    "total_return_pct": float("nan"),
                    "win_rate_pct": float("nan"),
                    "profit_factor": float("nan"),
                    "max_drawdown_pct": float("nan"),
                    "max_daily_drawdown_pct": float("nan"),
                    "average_rr_achieved": float("nan"),
                    "number_of_trades": 0,
                    "sharpe_ratio": float("nan"),
                    "days_to_reach_10pct_profit_target": pd.NA,
                    "target_reached": False,
                    "daily_dd_stop_count": 0,
                    "total_dd_stop_triggered": True,
                    "fees_total": 0.0,
                    "risk_per_trade_pct": payload.get("risk", {}).get("risk_per_trade_pct", payload.get("portfolio", {}).get("risk_per_trade_pct")),
                    "slippage_bps": payload.get("execution", {}).get("slippage_bps"),
                    "all_strategy_params": json.dumps(payload.get("strategy", {}), sort_keys=True),
                    "base_config_path": str(base_config_path),
                    "run_dir": "",
                    "run_error": str(exc),
                }
                | overrides
            )

    results = pd.DataFrame(rows)
    results.to_csv(output_dir / "sweep_results.csv", index=False)

    robust = results[
        (results["target_reached"] == True)  # noqa: E712
        & (results["profit_factor"] > 1.2)
        & (results["max_drawdown_pct"] > -8.0)
        & (results["max_daily_drawdown_pct"] > -4.0)
        & (results["daily_dd_stop_count"] == 0)
        & (results["total_dd_stop_triggered"] == False)  # noqa: E712
    ]
    robust.to_csv(output_dir / "robust_candidates.csv", index=False)
    _top_tables(results, output_dir)
    (output_dir / "summary.md").write_text("\n".join(_summary_lines(results, output_dir)) + "\n", encoding="utf-8")
    with (output_dir / "config.snapshot.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(sweep_cfg, handle, sort_keys=False)
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run intraday strategy parameter sweep")
    parser.add_argument("--config", required=True)
    parser.add_argument("--run-root", default="runs/intraday_sweeps")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output = run_intraday_sweep(Path(args.config), run_root=args.run_root)
    print(f"Intraday sweep saved to {output}")


if __name__ == "__main__":
    main()
