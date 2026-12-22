from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.backtest.engine import BacktestConfig, BacktestResult, run_backtest
from src.backtest.warmup import indicator_warmup, trim_to_requested_start
from src.config_utils import normalize_config_payload
from src.data.source_resolver import resolve_data_source_paths
from src.data.storage import load_funding, load_klines, load_mark_klines, write_dataframe
from src.reports.report import create_run_dir, save_run_artifacts


def load_config_payload(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def run_backtest_from_frames(
    config_payload: dict[str, Any],
    bars,
    funding,
    mark_bars=None,
    *,
    start_trading_at=None,
) -> tuple[BacktestConfig, BacktestResult]:
    """Bars before the start only warm the indicators; the result covers the bars from the start on."""
    resolved_payload = resolve_data_source_paths(config_payload)
    normalized_payload = normalize_config_payload(resolved_payload)
    config = BacktestConfig.from_dict(normalized_payload)
    result = run_backtest(
        bars=bars,
        funding=funding,
        config=config,
        mark_bars=mark_bars,
        start_trading_at=start_trading_at,
    )
    return config, trim_to_requested_start(result, config.timeframe)


def execute_backtest_from_frames(
    config_payload: dict[str, Any],
    bars,
    funding,
    mark_bars=None,
    run_root: str = "runs",
    *,
    start_trading_at=None,
) -> tuple[BacktestResult, Path]:
    config, result = run_backtest_from_frames(
        config_payload=config_payload,
        bars=bars,
        funding=funding,
        mark_bars=mark_bars,
        start_trading_at=start_trading_at,
    )
    run_dir = create_run_dir(config.report.run_name, root=run_root)
    save_run_artifacts(result=result, config=config, config_payload=config_payload, run_dir=run_dir)

    if config.report.save_processed_dataset:
        processed_path = Path(config.data.processed_dir) / f"{run_dir.name}_signals.csv"
        write_dataframe(result.signals, processed_path)

    return result, run_dir


def execute_backtest(
    config_payload: dict[str, Any],
    run_root: str = "runs",
) -> tuple[BacktestResult, Path]:
    resolved_payload = resolve_data_source_paths(config_payload)
    normalized_payload = normalize_config_payload(resolved_payload)
    config = BacktestConfig.from_dict(normalized_payload)
    history_start = None
    if config.start:
        history_start = (pd.Timestamp(config.start) - indicator_warmup(resolved_payload)).isoformat()
    klines = load_klines(Path(config.data.klines_path), start=history_start, end=config.end)
    funding = load_funding(Path(config.data.funding_path), start=history_start, end=config.end)
    mark_bars = None
    if config.data.mark_klines_path:
        mark_path = Path(config.data.mark_klines_path)
        if mark_path.exists():
            mark_bars = load_mark_klines(mark_path, start=history_start, end=config.end)
    return execute_backtest_from_frames(
        config_payload=config_payload,
        bars=klines,
        funding=funding,
        mark_bars=mark_bars,
        run_root=run_root,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Binance trend backtest")
    parser.add_argument("--config", default="configs/btc_donchian_4h.yaml")
    parser.add_argument("--run-root", default="runs")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config_path = Path(args.config)
    payload = load_config_payload(config_path)
    result, run_dir = execute_backtest(config_payload=payload, run_root=args.run_root)
    print(f"Run saved to {run_dir}")
    print(f"Total return: {result.metrics['total_return']:.2%}")
    print(f"Sharpe: {result.metrics['sharpe']:.3f}")


if __name__ == "__main__":
    main()
