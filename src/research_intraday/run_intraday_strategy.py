from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import yaml

from src.research_intraday.intraday_backtester import run_intraday_backtest
from src.research_intraday.metrics import compute_intraday_metrics
from src.research_intraday.intraday_storage import load_ohlcv, normalize_symbol, output_path
from src.research_intraday.strategies import (
    generate_asian_session_breakout_signals,
    generate_ema_pullback_trend_signals,
    generate_orb_breakout_signals,
    generate_vwap_mean_reversion_signals,
)


def _load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return payload or {}


def _strategy_name(payload: dict[str, Any]) -> str:
    strategy = payload.get("strategy", {})
    return str(strategy.get("name", "unknown_strategy"))


def _resolve_data_root(payload: dict[str, Any]) -> Path:
    data_cfg = payload.get("data", {})
    root = data_cfg.get("data_root", "data/raw/bybit_ccxt")
    return Path(root)


def _load_bars(payload: dict[str, Any]) -> dict[str, pd.DataFrame]:
    data_cfg = payload.get("data", {})
    symbol = normalize_symbol(str(data_cfg.get("symbol", "BTCUSDT")))
    start = data_cfg.get("start")
    end = data_cfg.get("end")
    root = _resolve_data_root(payload)
    strategy = _strategy_name(payload)

    needed: dict[str, str] = {}
    if strategy == "asian_session_breakout":
        needed["signal"] = str(payload.get("strategy", {}).get("timeframe", "15m"))
    elif strategy == "orb_breakout":
        needed["signal"] = str(payload.get("strategy", {}).get("timeframe", "15m"))
    elif strategy == "ema_pullback_trend":
        needed["signal"] = str(payload.get("strategy", {}).get("signal_timeframe", "15m"))
        needed["trend"] = str(payload.get("strategy", {}).get("trend_timeframe", "4h"))
    elif strategy == "vwap_mean_reversion":
        needed["signal"] = str(payload.get("strategy", {}).get("timeframe", "5m"))
    else:
        raise ValueError(f"Unsupported strategy name: {strategy}")

    out: dict[str, pd.DataFrame] = {}
    for key, timeframe in needed.items():
        path = output_path(root, symbol, timeframe)
        out[key] = load_ohlcv(path, start=start, end=end)
    return out


def _generate_signals(payload: dict[str, Any], bars: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    strategy_cfg = payload.get("strategy", {})
    strategy = _strategy_name(payload)
    if strategy == "asian_session_breakout":
        signal_bars = bars["signal"]
        signals = generate_asian_session_breakout_signals(signal_bars, strategy_cfg)
        return signal_bars, signals
    if strategy == "orb_breakout":
        signal_bars = bars["signal"]
        signals = generate_orb_breakout_signals(signal_bars, strategy_cfg)
        return signal_bars, signals
    if strategy == "ema_pullback_trend":
        signal_bars = bars["signal"]
        trend_bars = bars["trend"]
        signals = generate_ema_pullback_trend_signals(signal_bars, trend_bars, strategy_cfg)
        return signal_bars, signals
    if strategy == "vwap_mean_reversion":
        signal_bars = bars["signal"]
        signals = generate_vwap_mean_reversion_signals(signal_bars, strategy_cfg)
        return signal_bars, signals
    raise ValueError(f"Unsupported strategy name: {strategy}")


def _write_summary(path: Path, metrics: dict[str, Any]) -> None:
    lines = [
        f"# Intraday Strategy Summary: {metrics.get('strategy_name')}",
        "",
        f"- Total return: `{metrics.get('total_return_pct'):.2f}%`",
        f"- Win rate: `{metrics.get('win_rate_pct'):.2f}%`",
        f"- Profit factor: `{metrics.get('profit_factor')}`",
        f"- Max drawdown: `{metrics.get('max_drawdown_pct'):.2f}%`",
        f"- Max daily drawdown: `{metrics.get('max_daily_drawdown_pct'):.2f}%`",
        f"- Trades: `{metrics.get('number_of_trades')}`",
        f"- Sharpe: `{metrics.get('sharpe_ratio')}`",
        f"- Days to +10% target: `{metrics.get('days_to_reach_10pct_profit_target')}`",
        f"- Target reached: `{metrics.get('target_reached')}`",
        f"- Daily DD stops: `{metrics.get('daily_dd_stop_count')}`",
        f"- Total DD stop triggered: `{metrics.get('total_dd_stop_triggered')}`",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _plot_equity(equity: pd.DataFrame, path: Path) -> None:
    if equity.empty:
        return
    frame = equity.sort_values("timestamp")
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(frame["timestamp"], frame["equity"], label="equity")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _plot_drawdown(equity: pd.DataFrame, path: Path) -> None:
    if equity.empty:
        return
    frame = equity.sort_values("timestamp").copy()
    frame["drawdown"] = frame["equity"] / frame["equity"].cummax() - 1.0
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(frame["timestamp"], frame["drawdown"], label="drawdown")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _plot_daily_returns(equity: pd.DataFrame, path: Path) -> None:
    if equity.empty:
        return
    frame = equity.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame["date"] = frame["timestamp"].dt.floor("D")
    daily = frame.groupby("date", as_index=False).agg(equity=("equity", "last"))
    daily["ret"] = daily["equity"].pct_change().fillna(0.0)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(daily["date"], daily["ret"])
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def run_intraday_strategy_payload(payload: dict[str, Any], run_root: str = "runs/intraday") -> tuple[Path, dict[str, Any]]:
    bars = _load_bars(payload)
    signal_bars, signals = _generate_signals(payload, bars)
    trades, equity, daily, meta = run_intraday_backtest(bars=signal_bars, signals=signals, config=payload)

    initial_equity = float(payload.get("portfolio", {}).get("initial_equity", 5000.0))
    metrics = compute_intraday_metrics(
        trades=trades,
        equity=equity,
        daily_metrics=daily,
        initial_equity=initial_equity,
        target_profit_pct=10.0,
        meta=meta,
    )
    metrics["strategy_name"] = _strategy_name(payload)

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    run_dir = Path(run_root) / f"{timestamp}_{metrics['strategy_name']}"
    run_dir.mkdir(parents=True, exist_ok=False)

    with (run_dir / "config.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(payload, handle, sort_keys=False)
    with (run_dir / "metrics.json").open("w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2, sort_keys=True)
    trades.to_csv(run_dir / "trades.csv", index=False)
    equity.to_csv(run_dir / "equity.csv", index=False)
    daily.to_csv(run_dir / "daily_metrics.csv", index=False)
    _write_summary(run_dir / "summary.md", metrics)

    if bool(payload.get("report", {}).get("save_plots", True)):
        plot_dir = run_dir / "plots"
        plot_dir.mkdir(parents=True, exist_ok=True)
        _plot_equity(equity, plot_dir / "equity.png")
        _plot_drawdown(equity, plot_dir / "drawdown.png")
        _plot_daily_returns(equity, plot_dir / "daily_returns.png")

    return run_dir, metrics


def run_intraday_strategy(config_path: Path, run_root: str = "runs/intraday") -> tuple[Path, dict[str, Any]]:
    payload = _load_config(config_path)
    return run_intraday_strategy_payload(payload, run_root=run_root)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run single intraday strategy config")
    parser.add_argument("--config", required=True)
    parser.add_argument("--run-root", default="runs/intraday")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_dir, metrics = run_intraday_strategy(Path(args.config), run_root=args.run_root)
    print(f"Intraday run saved: {run_dir}")
    print(f"Total return: {metrics['total_return_pct']:.2f}%")


if __name__ == "__main__":
    main()
