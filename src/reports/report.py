from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import yaml

from src.backtest.engine import BacktestConfig, BacktestResult
from src.reports.attribution import save_attribution_artifacts
from src.reports.common import MARK_PRICE_WARNING, write_markdown
from src.reports.liquidation_safety import save_liquidation_safety_artifacts


def create_run_dir(run_name: str, root: str = "runs") -> Path:
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    run_dir = Path(root) / f"{timestamp}_{run_name}"
    run_dir.mkdir(parents=True, exist_ok=False)
    return run_dir


def save_equity_curve_plot(equity_curve, path: Path, title: str = "Equity Curve") -> None:
    plt.figure(figsize=(12, 6))
    plt.plot(equity_curve["timestamp"], equity_curve["equity"], label="Equity")
    plt.title(title)
    plt.xlabel("Timestamp")
    plt.ylabel("Equity")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def save_plot(result: BacktestResult, path: Path) -> None:
    save_equity_curve_plot(result.equity_curve, path)


def _run_summary_lines(
    result: BacktestResult,
    config: BacktestConfig,
    liquidation_summary: dict[str, Any],
    *,
    mark_fallback_bars: int = 0,
) -> list[str]:
    metrics = result.metrics
    lines = [
        f"# {config.report.run_name}",
        "",
        f"- Symbol: `{config.symbol}`",
        f"- Timeframe: `{config.timeframe}`",
        f"- Total return: `{metrics['total_return']:.2%}`",
        f"- CAGR: `{metrics['cagr']:.2%}`",
        f"- Sharpe: `{metrics['sharpe']:.3f}`",
        f"- Max drawdown: `{metrics['max_drawdown']:.2%}`",
        f"- Trades: `{int(metrics['trades'])}`",
        f"- Fees total: `{metrics.get('fees_total', 0.0):.2f}`",
        f"- Funding total: `{metrics.get('funding_total', 0.0):.2f}`",
        f"- Mark fallback mode: `{metrics.get('mark_fallback_mode', 'allow_last_fallback')}`",
        f"- Requested start: `{metrics.get('requested_start')}`",
        f"- Effective start: `{metrics.get('effective_start')}`",
        f"- Mark-price fallback bars: `{int(metrics.get('mark_fallback_bars', mark_fallback_bars))}`",
        "",
        "## Liquidation Safety",
        "",
        f"- Max effective leverage: `{liquidation_summary.get('max_effective_leverage')}`",
        f"- Median effective leverage: `{liquidation_summary.get('median_effective_leverage')}`",
        f"- Min liquidation buffer: `{liquidation_summary.get('min_liquidation_buffer')}`",
        f"- Trades with low liquidation buffer: `{liquidation_summary.get('trades_with_low_liquidation_buffer')}`",
        f"- Trades that would touch liquidation approx: `{liquidation_summary.get('trades_that_would_touch_liquidation_approx')}`",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def save_run_artifacts(
    result: BacktestResult,
    config: BacktestConfig,
    config_payload: dict[str, Any],
    run_dir: Path,
) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)

    result.equity_curve.to_csv(run_dir / "equity_curve.csv", index=False)
    result.trades.to_csv(run_dir / "trades.csv", index=False)
    result.funding_ledger.to_csv(run_dir / "funding_ledger.csv", index=False)
    result.signals.to_csv(run_dir / "signals.csv", index=False)

    with (run_dir / "metrics.json").open("w", encoding="utf-8") as handle:
        json.dump(result.metrics, handle, indent=2, sort_keys=True)

    with (run_dir / "config.snapshot.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(config_payload, handle, sort_keys=False)

    with (run_dir / "config.normalized.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(config.to_dict(), handle, sort_keys=False)

    save_plot(result, run_dir / "equity_curve.png")
    save_attribution_artifacts(result.trades, run_dir)
    _, liquidation_summary = save_liquidation_safety_artifacts(result.trades, result.signals, run_dir)
    mark_fallback_bars = int(result.metrics.get("mark_fallback_bars", 0.0))
    write_markdown(
        run_dir / "summary.md",
        _run_summary_lines(result, config, liquidation_summary, mark_fallback_bars=mark_fallback_bars),
    )
