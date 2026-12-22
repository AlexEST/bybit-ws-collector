"""One-shot evaluation of the pre-registered audit configurations. Rules: docs/audit_2026_12_prereg.md."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.research.audit_strategies import (
    CONFIGURATIONS,
    PRIMARY_SLIPPAGE,
    SIX_ASSETS,
    bootstrap_sharpe,
    equal_weight,
    load_market_bars,
    max_drawdown,
    sharpe_ratio,
)

INFORMATIONAL_SLIPPAGE = 3e-4
DEVELOPMENT_START = pd.Timestamp("2020-04-01", tz="UTC")
FORWARD_START = pd.Timestamp("2026-05-05", tz="UTC")
FORWARD_END = pd.Timestamp("2026-12-21", tz="UTC")
BACKWARD_EXCLUDED = "BTCUSDT"


@dataclass(frozen=True)
class SleeveTask:
    configuration: str
    symbol: str
    slippage: float
    data_root: Path


@dataclass(frozen=True)
class SleeveReturns:
    task: SleeveTask
    bybit: pd.Series
    backward: pd.Series


def run_sleeve(task: SleeveTask) -> SleeveReturns:
    sleeve, _ = CONFIGURATIONS[task.configuration]

    def load(venue: str) -> pd.DataFrame:
        folder = task.data_root / venue
        return load_market_bars(folder / f"{task.symbol}_4h.csv", folder / f"{task.symbol}_funding.csv")

    bybit = sleeve(load("bybit").loc[DEVELOPMENT_START:], task.slippage)
    bybit = bybit[bybit.index <= FORWARD_END]
    if task.symbol == BACKWARD_EXCLUDED:
        return SleeveReturns(task, bybit, pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC")))
    backward = sleeve(load("binance"), task.slippage)
    return SleeveReturns(task, bybit, backward[backward.index < bybit.index[0]])


def summarize(configuration: str, slippage: float, period: str, daily_returns: pd.Series) -> dict[str, object]:
    interval = bootstrap_sharpe(daily_returns)
    return {
        "configuration": configuration,
        "slippage_bps": slippage * 1e4,
        "period": period,
        "first_day": daily_returns.index[0].date(),
        "last_day": daily_returns.index[-1].date(),
        "days": len(daily_returns),
        "total_return_pct": 100 * ((1 + daily_returns).prod() - 1),
        "sharpe": sharpe_ratio(daily_returns),
        "sharpe_low95": interval.low,
        "sharpe_high95": interval.high,
        "p_one_sided": interval.p_not_positive,
        "max_drawdown_pct": 100 * max_drawdown(daily_returns),
    }


def evaluate(data_root: Path) -> pd.DataFrame:
    tasks = [
        SleeveTask(name, symbol, slippage, data_root)
        for name, (_, symbols) in CONFIGURATIONS.items()
        for symbol in symbols
        for slippage in (PRIMARY_SLIPPAGE, INFORMATIONAL_SLIPPAGE)
    ]
    with ProcessPoolExecutor(max_workers=8) as pool:
        sleeves = list(pool.map(run_sleeve, tasks))
    rows: list[dict[str, object]] = []
    for name in CONFIGURATIONS:
        for slippage in (PRIMARY_SLIPPAGE, INFORMATIONAL_SLIPPAGE):
            chosen = [s for s in sleeves if s.task.configuration == name and s.task.slippage == slippage]
            bybit = equal_weight([s.bybit for s in chosen])
            backward = equal_weight([s.backward for s in chosen if not s.backward.empty])
            pooled = equal_weight([pd.concat([s.backward, s.bybit]) if len(s.backward) else s.bybit for s in chosen])
            periods = {
                "backward": backward,
                "development": bybit[bybit.index < FORWARD_START],
                "forward": bybit[bybit.index >= FORWARD_START],
                "pooled": pooled,
            }
            rows.extend(summarize(name, slippage, period, returns) for period, returns in periods.items())
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the pre-registered audit holdout evaluation")
    parser.add_argument("--data-root", type=Path, default=Path("data/raw/audit_2026_12"))
    parser.add_argument("--output", type=Path, default=Path("runs/audit_2026_12/holdout_summary.csv"))
    args = parser.parse_args()
    missing = [s for s in SIX_ASSETS if not (args.data_root / "bybit" / f"{s}_4h.csv").exists()]
    if missing:
        raise FileNotFoundError(f"No audit data for {missing} under {args.data_root}")
    summary = evaluate(args.data_root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.output, index=False)
    print(summary.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
