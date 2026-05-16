"""Pre-registered single-shot HyroTrader gate test on BTC+ETH dual-asset Donchian.

This is NOT a parameter sweep. The configuration is fixed: BTC+ETH simultaneous,
position_size 0.20 each, risk_per_trade 1.5%, mandatory stop, 10 bps slippage,
OOS 2025+2026. Six pre-registered conditions; ALL must pass for the strategy to
proceed to active-enforcement implementation.

Pre-registered gate (do NOT move goalposts after running):
  1. Post-hoc daily-DD: 0 days where intraday peak-to-current drawdown >= 4% of initial balance.
  2. Post-hoc max-loss: 0 timestamps where equity <= 92% of initial balance.
  3. Combined PF >= 1.6 over OOS 2025+2026 at 10 bps.
  4. Combined max-drawdown <= 8% on OOS 2025+2026.
  5. >= 20 completed trades on OOS 2025+2026 (BTC + ETH combined).
  6. Combined return >= 10% over OOS 2025+2026 (HyroTrader Phase 1 target).
"""
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.backtest.run_backtest import execute_backtest, load_config_payload
from src.challenge.hyro_metrics import build_daily_equity


INITIAL_BALANCE = 5000.0
DAILY_DD_BUFFER_PCT = 4.0
MAX_LOSS_BUFFER_PCT = 8.0
PF_GATE = 1.6
MAX_DD_GATE_PCT = 8.0
MIN_TRADES_GATE = 20
RETURN_GATE_PCT = 10.0


def _load_run_artifacts(run_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    equity = pd.read_csv(run_dir / "equity_curve.csv")
    equity["timestamp"] = pd.to_datetime(equity["timestamp"], utc=True, format="mixed")
    trades = pd.read_csv(run_dir / "trades.csv")
    if not trades.empty and "exit_time" in trades.columns:
        trades["exit_time"] = pd.to_datetime(trades["exit_time"], utc=True, format="mixed", errors="coerce")
    metrics_path = run_dir / "metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    return equity, trades, metrics


def _combine_equity(btc_equity: pd.DataFrame, eth_equity: pd.DataFrame) -> pd.DataFrame:
    """Combine two single-asset equity curves into a portfolio equity curve.

    Each backtest started with INITIAL_BALANCE. Combined portfolio_equity(t) =
    btc_equity(t) + eth_equity(t) - INITIAL_BALANCE (subtract one duplicate base).
    """
    btc = btc_equity[["timestamp", "equity"]].rename(columns={"equity": "btc_equity"})
    eth = eth_equity[["timestamp", "equity"]].rename(columns={"equity": "eth_equity"})
    merged = pd.merge_asof(
        btc.sort_values("timestamp"),
        eth.sort_values("timestamp"),
        on="timestamp",
        direction="backward",
    )
    merged["eth_equity"] = merged["eth_equity"].fillna(INITIAL_BALANCE)
    merged["equity"] = merged["btc_equity"] + merged["eth_equity"] - INITIAL_BALANCE
    return merged[["timestamp", "equity", "btc_equity", "eth_equity"]]


def _evaluate_gate(
    combined_equity: pd.DataFrame,
    btc_trades: pd.DataFrame,
    eth_trades: pd.DataFrame,
) -> dict[str, Any]:
    daily_dd_limit_usdt = INITIAL_BALANCE * DAILY_DD_BUFFER_PCT / 100.0
    max_loss_floor = INITIAL_BALANCE * (1.0 - MAX_LOSS_BUFFER_PCT / 100.0)

    daily_eq = build_daily_equity(
        combined_equity[["timestamp", "equity"]],
        initial_balance=INITIAL_BALANCE,
        daily_drawdown_limit_usdt=daily_dd_limit_usdt,
        daily_drawdown_mode="standard_trailing",
    )
    daily_dd_breaches = int((daily_eq["max_daily_dd"] >= daily_dd_limit_usdt).sum()) if not daily_eq.empty else 0
    max_daily_dd_observed_usdt = float(daily_eq["max_daily_dd"].max()) if not daily_eq.empty else 0.0
    max_daily_dd_observed_pct = max_daily_dd_observed_usdt / INITIAL_BALANCE * 100.0

    max_loss_breach_count = int((combined_equity["equity"] <= max_loss_floor).sum())
    final_equity = float(combined_equity["equity"].iloc[-1])
    initial_equity = float(combined_equity["equity"].iloc[0])
    total_return_pct = (final_equity - initial_equity) / initial_equity * 100.0

    running_max = combined_equity["equity"].cummax()
    drawdown = combined_equity["equity"] / running_max - 1.0
    max_drawdown_pct = float(drawdown.min()) * 100.0

    combined_trades = pd.concat([btc_trades, eth_trades], ignore_index=True)
    n_trades = int(len(combined_trades))

    if "net_pnl" in combined_trades.columns and not combined_trades.empty:
        positive_pnl = float(combined_trades.loc[combined_trades["net_pnl"] > 0, "net_pnl"].sum())
        negative_pnl = float(combined_trades.loc[combined_trades["net_pnl"] < 0, "net_pnl"].sum())
        profit_factor = positive_pnl / abs(negative_pnl) if negative_pnl != 0 else float("inf")
    else:
        profit_factor = 0.0

    valid_trading_days = 0
    if not combined_trades.empty and "exit_time" in combined_trades.columns:
        combined_trades["exit_day"] = combined_trades["exit_time"].dt.floor("D")
        valid_trading_days = int(combined_trades["exit_day"].nunique())

    gate_results = {
        "1_daily_dd_breaches": {
            "value": daily_dd_breaches,
            "threshold": 0,
            "pass": daily_dd_breaches == 0,
        },
        "2_max_loss_breaches": {
            "value": max_loss_breach_count,
            "threshold": 0,
            "pass": max_loss_breach_count == 0,
        },
        "3_profit_factor_ge_1_6": {
            "value": round(profit_factor, 3),
            "threshold": PF_GATE,
            "pass": profit_factor >= PF_GATE,
        },
        "4_max_drawdown_le_8pct": {
            "value": round(max_drawdown_pct, 3),
            "threshold": -MAX_DD_GATE_PCT,
            "pass": max_drawdown_pct >= -MAX_DD_GATE_PCT,
        },
        "5_n_trades_ge_20": {
            "value": n_trades,
            "threshold": MIN_TRADES_GATE,
            "pass": n_trades >= MIN_TRADES_GATE,
        },
        "6_return_ge_10pct": {
            "value": round(total_return_pct, 3),
            "threshold": RETURN_GATE_PCT,
            "pass": total_return_pct >= RETURN_GATE_PCT,
        },
    }
    all_pass = all(item["pass"] for item in gate_results.values())

    return {
        "verdict": "PASS" if all_pass else "FAIL",
        "all_six_pass": all_pass,
        "n_failing": sum(1 for item in gate_results.values() if not item["pass"]),
        "gate": gate_results,
        "diagnostics": {
            "initial_equity": initial_equity,
            "final_equity": final_equity,
            "total_return_pct": round(total_return_pct, 3),
            "max_drawdown_pct": round(max_drawdown_pct, 3),
            "max_daily_dd_observed_pct": round(max_daily_dd_observed_pct, 3),
            "daily_dd_limit_pct": DAILY_DD_BUFFER_PCT,
            "max_loss_floor_equity": max_loss_floor,
            "n_btc_trades": int(len(btc_trades)),
            "n_eth_trades": int(len(eth_trades)),
            "n_trades_total": n_trades,
            "profit_factor": round(profit_factor, 3),
            "valid_trading_days_combined": valid_trading_days,
        },
    }


def _write_verdict_md(result: dict[str, Any], output_dir: Path) -> None:
    diag = result["diagnostics"]
    lines = [
        f"# BTC+ETH Donchian-4h Risk-Reduced HyroTrader Gate — **{result['verdict']}**",
        "",
        "Pre-registered single-shot test. Configuration was fixed BEFORE running. No parameter sweep.",
        "",
        "## Configuration",
        "",
        f"- Universe: BTC + ETH (Bybit linear perps) simultaneous",
        f"- Position size fraction: 0.20 each (total exposure 0.40)",
        f"- Per-trade risk cap: 1.5% (vs HyroTrader 3% rule)",
        f"- Mandatory stop on entry: yes",
        f"- Slippage: 10 bps, taker fee: 5 bps (Bybit baseline)",
        f"- Period: OOS 2025-01-01 → 2026-05-03 (17 months)",
        f"- Strategy params: donchian_window=55, atr_window=20, atr_multiplier=3.0, regime_ma_window=200 (UNCHANGED from confirmed-edge baseline)",
        "",
        "## Pre-registered gate (all 6 must PASS)",
        "",
        "| # | Condition | Threshold | Observed | Status |",
        "|---|---|---|---|---|",
    ]
    for key, item in result["gate"].items():
        lines.append(
            f"| {key.split('_')[0]} | {key.replace('_', ' ')} | {item['threshold']} | {item['value']} | "
            f"{'✓ PASS' if item['pass'] else '✗ FAIL'} |"
        )
    lines.extend(
        [
            "",
            f"**Failing conditions: `{result['n_failing']}`**",
            "",
            "## Diagnostics",
            "",
            f"- Initial equity: `{diag['initial_equity']:.2f}` USDT",
            f"- Final equity: `{diag['final_equity']:.2f}` USDT",
            f"- Total return: `{diag['total_return_pct']:+.2f}%`",
            f"- Combined max drawdown: `{diag['max_drawdown_pct']:+.2f}%`",
            f"- Worst observed daily DD (intraday peak-trail): `{diag['max_daily_dd_observed_pct']:.2f}%` (limit: {diag['daily_dd_limit_pct']:.1f}%)",
            f"- Profit factor: `{diag['profit_factor']:.3f}`",
            f"- BTC trades: `{diag['n_btc_trades']}`, ETH trades: `{diag['n_eth_trades']}`, total: `{diag['n_trades_total']}`",
            f"- Valid trading days (combined): `{diag['valid_trading_days_combined']}`",
            "",
            "## Decision",
            "",
        ]
    )
    if result["all_six_pass"]:
        lines.append("**All 6 gate conditions passed.** Proceed to active daily-DD/max-loss enforcement implementation, then final HyroTrader-simulator validation.")
    else:
        lines.append(
            f"**{result['n_failing']} gate condition(s) failed.** Per pre-registration: do NOT iterate sizing or parameters. Close the Donchian-on-HyroTrader direction. The 4-stage research arc (BTC alone → BTC+ETH structural confirm → risk-reduced variant → fail) yields the conclusion: this strategy family cannot be made HyroTrader-compatible by sizing reduction alone."
        )
    (output_dir / "gate_verdict.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_gate(run_root: str = "runs/dual_asset_hyro_gate") -> dict[str, Any]:
    btc_config = Path("configs/multi_asset/btc_donchian_hyro_gate.yaml")
    eth_config = Path("configs/multi_asset/eth_donchian_hyro_gate.yaml")

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_dir = Path(run_root) / f"{timestamp}_gate"
    output_dir.mkdir(parents=True, exist_ok=True)

    btc_payload = load_config_payload(btc_config)
    btc_result, btc_run_dir = execute_backtest(btc_payload, run_root=str(output_dir / "btc_run"))
    eth_payload = load_config_payload(eth_config)
    eth_result, eth_run_dir = execute_backtest(eth_payload, run_root=str(output_dir / "eth_run"))

    btc_equity, btc_trades, btc_metrics = _load_run_artifacts(btc_run_dir)
    eth_equity, eth_trades, eth_metrics = _load_run_artifacts(eth_run_dir)

    combined = _combine_equity(btc_equity, eth_equity)
    combined.to_csv(output_dir / "combined_equity.csv", index=False)
    btc_trades.to_csv(output_dir / "btc_trades.csv", index=False)
    eth_trades.to_csv(output_dir / "eth_trades.csv", index=False)

    result = _evaluate_gate(combined, btc_trades, eth_trades)
    result["btc_run_dir"] = str(btc_run_dir)
    result["eth_run_dir"] = str(eth_run_dir)
    result["btc_metrics"] = btc_metrics
    result["eth_metrics"] = eth_metrics

    with (output_dir / "gate_result.json").open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, default=str)
    _write_verdict_md(result, output_dir)
    print(f"Gate verdict: {result['verdict']}")
    print(f"Failing: {result['n_failing']}")
    print(f"Output: {output_dir}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-registered BTC+ETH Donchian risk-reduced HyroTrader gate")
    parser.add_argument("--run-root", default="runs/dual_asset_hyro_gate")
    args = parser.parse_args()
    run_gate(run_root=args.run_root)


if __name__ == "__main__":
    main()
