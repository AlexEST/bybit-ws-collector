from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.backtest.metrics import metrics_frame
from src.backtest.run_backtest import execute_backtest, load_config_payload
from src.research.common import apply_overrides, iter_grid


def run_sweep(sweep_path: Path) -> Path:
    with sweep_path.open("r", encoding="utf-8") as handle:
        sweep_payload = yaml.safe_load(handle)

    base_config_path = Path(sweep_payload["base_config"])
    base_config = load_config_payload(base_config_path)
    sort_by = sweep_payload.get("sort_by", "sharpe")
    combinations = iter_grid(sweep_payload["grid"])
    sweep_root = Path("runs") / f"sweep_{sweep_path.stem}"
    sweep_root.mkdir(parents=True, exist_ok=True)

    summary_rows: list[dict[str, Any]] = []
    for index, overrides in enumerate(combinations, start=1):
        payload = apply_overrides(base_config, overrides)
        payload["report"]["run_name"] = f"{base_config['report']['run_name']}_{index:03d}"
        result, run_dir = execute_backtest(config_payload=payload, run_root=str(sweep_root))

        summary_row: dict[str, Any] = {"run_dir": str(run_dir)}
        summary_row.update(overrides)
        summary_row.update(result.metrics)
        summary_rows.append(summary_row)

    summary = metrics_frame(summary_rows)
    ascending = sort_by in {"max_drawdown"}
    if sort_by in summary.columns:
        summary = summary.sort_values(sort_by, ascending=ascending).reset_index(drop=True)
    summary_path = sweep_root / "summary.csv"
    summary.to_csv(summary_path, index=False)
    return summary_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run parameter sweep")
    parser.add_argument("--config", default="configs/sweeps/btc_donchian_grid.yaml")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    summary_path = run_sweep(Path(args.config))
    print(f"Sweep summary saved to {summary_path}")


if __name__ == "__main__":
    main()
