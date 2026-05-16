"""Standalone Bollinger-reversion backtester (independent of Donchian engine).

Reuses execution helpers (fee, fill prices) but has its own bar-by-bar loop tailored
to mean-reversion semantics: BB-cross entry, middle-band exit, ATR fixed stop.

Outputs the same artifact set as the Donchian engine (equity_curve.csv, trades.csv,
metrics.json) for compatibility with downstream analytics.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from src.backtest.execution import close_fill_price, fee_amount, round_quantity, stop_exit_fill_price
from src.data.storage import load_funding, load_klines
from src.strategies.bollinger_reversion import BollingerReversionConfig, initial_stop, prepare_br_frame, should_exit, signal_at


@dataclass(frozen=True)
class BRBacktestConfig:
    symbol: str
    timeframe: str
    start: str | None
    end: str | None
    klines_path: str
    initial_cash: float
    position_size_fraction: float
    leverage: float
    taker_fee_bps: float
    slippage_bps: float
    tick_size: float
    step_size: float
    risk_per_trade_fraction: float | None
    bb_window: int = 20
    bb_std_mult: float = 2.0
    atr_window: int = 14
    atr_stop_mult: float = 2.0
    direction: str = "both"


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as h:
        return yaml.safe_load(h) or {}


def _entry_fill(bar_open: float, side: int, slippage_bps: float, tick_size: float) -> float:
    slip = slippage_bps / 10_000.0
    if side > 0:
        return _round_to_tick(bar_open * (1.0 + slip), tick_size, side)
    return _round_to_tick(bar_open * (1.0 - slip), tick_size, side)


def _round_to_tick(price: float, tick_size: float, side: int) -> float:
    if tick_size <= 0:
        return price
    if side > 0:
        return float(np.ceil(price / tick_size) * tick_size)
    return float(np.floor(price / tick_size) * tick_size)


def _target_qty(equity: float, fill_price: float, config: BRBacktestConfig, stop_distance: float | None) -> float:
    if equity <= 0 or fill_price <= 0:
        return 0.0
    notional_cap = equity * config.position_size_fraction * config.leverage / fill_price
    risk_cap = float("inf")
    if config.risk_per_trade_fraction and stop_distance and stop_distance > 0:
        budget = equity * config.risk_per_trade_fraction
        risk_cap = budget / stop_distance
    qty = min(notional_cap, risk_cap)
    return round_quantity(qty, config.step_size)


def run_br_backtest(config: BRBacktestConfig) -> dict[str, Any]:
    bars = load_klines(Path(config.klines_path), start=config.start, end=config.end)
    br_cfg = BollingerReversionConfig(
        bb_window=config.bb_window,
        bb_std_mult=config.bb_std_mult,
        atr_window=config.atr_window,
        atr_stop_mult=config.atr_stop_mult,
        direction=config.direction,
    )
    frame = prepare_br_frame(bars, br_cfg)

    cash = config.initial_cash
    equity_rows = []
    trades = []
    position_side = 0
    position_qty = 0.0
    entry_price = 0.0
    entry_time = None
    stop_price = None
    initial_r_abs = None
    trade_id = 0
    fee_rate = config.taker_fee_bps / 10_000.0

    for i in range(len(frame)):
        row = frame.iloc[i]
        prev = frame.iloc[i - 1] if i > 0 else None
        ts = row["open_time"]
        bar_open = float(row["open"])
        bar_high = float(row["high"])
        bar_low = float(row["low"])
        bar_close = float(row["close"])

        if position_side != 0:
            stop_hit = False
            exit_price = None
            exit_reason = None
            if stop_price is not None:
                if position_side > 0 and bar_low <= stop_price:
                    exit_price = stop_exit_fill_price(
                        position_side="long",
                        stop_price=stop_price,
                        bar_open=bar_open,
                        bar_high=bar_high,
                        bar_low=bar_low,
                        tick_size=config.tick_size,
                        slippage_bps=config.slippage_bps,
                        stop_extra_slippage_bps=0.0,
                    )
                    exit_reason = "atr_stop"
                    stop_hit = True
                elif position_side < 0 and bar_high >= stop_price:
                    exit_price = stop_exit_fill_price(
                        position_side="short",
                        stop_price=stop_price,
                        bar_open=bar_open,
                        bar_high=bar_high,
                        bar_low=bar_low,
                        tick_size=config.tick_size,
                        slippage_bps=config.slippage_bps,
                        stop_extra_slippage_bps=0.0,
                    )
                    exit_reason = "atr_stop"
                    stop_hit = True
            if not stop_hit and should_exit(row, position_side):
                exit_price = close_fill_price(
                    price=bar_close,
                    side="sell" if position_side > 0 else "buy",
                    tick_size=config.tick_size,
                    slippage_bps=config.slippage_bps,
                )
                exit_reason = "middle_band"
            if exit_price is not None:
                exit_fee = fee_amount(exit_price * position_qty, fee_rate)
                if position_side > 0:
                    gross = (exit_price - entry_price) * position_qty
                else:
                    gross = (entry_price - exit_price) * position_qty
                net_pnl = gross - exit_fee
                cash += net_pnl
                trades.append(
                    {
                        "trade_id": trade_id,
                        "symbol": config.symbol,
                        "side": "long" if position_side > 0 else "short",
                        "entry_time": entry_time,
                        "exit_time": ts,
                        "entry_price": entry_price,
                        "exit_price": exit_price,
                        "quantity": position_qty,
                        "gross_pnl": gross,
                        "fees": exit_fee,
                        "net_pnl": net_pnl,
                        "exit_reason": exit_reason,
                        "initial_r_abs": initial_r_abs,
                        "position_risk_usdt": initial_r_abs * position_qty if initial_r_abs else None,
                    }
                )
                position_side = 0
                position_qty = 0.0
                entry_price = 0.0
                stop_price = None
                initial_r_abs = None

        if position_side == 0:
            sig = signal_at(row, prev, br_cfg) if prev is not None else 0
            if sig != 0:
                fill_price = _entry_fill(bar_close, sig, config.slippage_bps, config.tick_size)
                stop_candidate = initial_stop(fill_price, sig, row.get("atr_lagged"), br_cfg)
                stop_distance = abs(fill_price - stop_candidate) if stop_candidate is not None else None
                # Compute current equity on bar close before sizing
                cur_equity = cash
                if position_side != 0:
                    if position_side > 0:
                        cur_equity = cash + (bar_close - entry_price) * position_qty
                    else:
                        cur_equity = cash + (entry_price - bar_close) * position_qty
                qty = _target_qty(cur_equity, fill_price, config, stop_distance)
                if qty > 0 and stop_candidate is not None:
                    entry_fee = fee_amount(fill_price * qty, fee_rate)
                    position_side = sig
                    position_qty = qty
                    entry_price = fill_price
                    entry_time = ts
                    stop_price = stop_candidate
                    initial_r_abs = stop_distance
                    trade_id += 1
                    cash -= entry_fee

        if position_side > 0:
            mark_pnl = (bar_close - entry_price) * position_qty
        elif position_side < 0:
            mark_pnl = (entry_price - bar_close) * position_qty
        else:
            mark_pnl = 0.0
        equity = cash + mark_pnl
        equity_rows.append({"timestamp": ts, "equity": equity, "cash": cash, "position_side": position_side, "position_qty": position_qty})

    if position_side != 0:
        last = frame.iloc[-1]
        exit_price = close_fill_price(
            price=float(last["close"]),
            side="sell" if position_side > 0 else "buy",
            tick_size=config.tick_size,
            slippage_bps=config.slippage_bps,
        )
        exit_fee = fee_amount(exit_price * position_qty, fee_rate)
        if position_side > 0:
            gross = (exit_price - entry_price) * position_qty
        else:
            gross = (entry_price - exit_price) * position_qty
        net_pnl = gross - exit_fee
        trades.append(
            {
                "trade_id": trade_id,
                "symbol": config.symbol,
                "side": "long" if position_side > 0 else "short",
                "entry_time": entry_time,
                "exit_time": last["open_time"],
                "entry_price": entry_price,
                "exit_price": exit_price,
                "quantity": position_qty,
                "gross_pnl": gross,
                "fees": exit_fee,
                "net_pnl": net_pnl,
                "exit_reason": "end_of_test",
                "initial_r_abs": initial_r_abs,
                "position_risk_usdt": initial_r_abs * position_qty if initial_r_abs else None,
            }
        )
        cash += net_pnl
        equity_rows[-1]["equity"] = cash

    equity_df = pd.DataFrame(equity_rows)
    trades_df = pd.DataFrame(trades)

    if not equity_df.empty:
        eq = equity_df["equity"].astype(float)
        running_max = eq.cummax()
        dd = eq / running_max - 1.0
        max_dd = float(dd.min())
        total_return = float(eq.iloc[-1] / eq.iloc[0] - 1.0)
        daily = equity_df.set_index("timestamp")["equity"].astype(float).resample("1D").last().dropna()
        daily_ret = daily.pct_change().dropna()
        sharpe = float(daily_ret.mean() / daily_ret.std() * (365 ** 0.5)) if daily_ret.std() > 0 else 0.0
        if not trades_df.empty:
            pos = float(trades_df.loc[trades_df["net_pnl"] > 0, "net_pnl"].sum())
            neg = float(trades_df.loc[trades_df["net_pnl"] < 0, "net_pnl"].sum())
            pf = pos / abs(neg) if neg != 0 else float("inf")
            win_rate = float((trades_df["net_pnl"] > 0).mean())
        else:
            pf = 0.0
            win_rate = 0.0
    else:
        max_dd = 0.0
        total_return = 0.0
        sharpe = 0.0
        pf = 0.0
        win_rate = 0.0

    metrics = {
        "symbol": config.symbol,
        "n_trades": int(len(trades_df)),
        "total_return": total_return,
        "max_drawdown": max_dd,
        "sharpe": sharpe,
        "profit_factor": pf,
        "win_rate": win_rate,
        "final_equity": float(equity_df["equity"].iloc[-1]) if not equity_df.empty else config.initial_cash,
    }
    return {"equity": equity_df, "trades": trades_df, "metrics": metrics}


def execute_from_config(config_path: Path, run_root: str = "runs") -> Path:
    payload = _load_yaml(config_path)
    cfg = BRBacktestConfig(
        symbol=payload["symbol"],
        timeframe=payload["timeframe"],
        start=payload.get("start"),
        end=payload.get("end"),
        klines_path=payload["data"]["klines_path"],
        initial_cash=float(payload["execution"]["initial_cash"]),
        position_size_fraction=float(payload["execution"]["position_size_fraction"]),
        leverage=float(payload["execution"].get("leverage", 1.0)),
        taker_fee_bps=float(payload["execution"]["taker_fee_bps"]),
        slippage_bps=float(payload["execution"]["slippage_bps"]),
        tick_size=float(payload["execution"]["tick_size"]),
        step_size=float(payload["execution"]["step_size"]),
        risk_per_trade_fraction=payload["execution"].get("risk_per_trade_fraction"),
        bb_window=int(payload["strategy"].get("bb_window", 20)),
        bb_std_mult=float(payload["strategy"].get("bb_std_mult", 2.0)),
        atr_window=int(payload["strategy"].get("atr_window", 14)),
        atr_stop_mult=float(payload["strategy"].get("atr_stop_mult", 2.0)),
        direction=str(payload["strategy"].get("direction", "both")),
    )
    result = run_br_backtest(cfg)
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    run_name = payload.get("report", {}).get("run_name", "br_run")
    run_dir = Path(run_root) / f"{timestamp}_{run_name}"
    run_dir.mkdir(parents=True, exist_ok=True)
    result["equity"].to_csv(run_dir / "equity_curve.csv", index=False)
    result["trades"].to_csv(run_dir / "trades.csv", index=False)
    with (run_dir / "metrics.json").open("w", encoding="utf-8") as h:
        json.dump(result["metrics"], h, indent=2, default=str)
    return run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Bollinger-reversion backtest")
    parser.add_argument("--config", required=True)
    parser.add_argument("--run-root", default="runs")
    args = parser.parse_args()
    run_dir = execute_from_config(Path(args.config), run_root=args.run_root)
    metrics_path = run_dir / "metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    print(f"Run: {run_dir}")
    print(f"Trades: {metrics['n_trades']} | Return: {metrics['total_return']*100:+.2f}% | Sharpe: {metrics['sharpe']:.3f} | PF: {metrics['profit_factor']:.3f} | MaxDD: {metrics['max_drawdown']*100:.2f}%")


if __name__ == "__main__":
    main()
