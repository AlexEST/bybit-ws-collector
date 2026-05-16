"""Pre-registered single-shot CFT 2-Phase gate test on BTC+ETH dual-asset Donchian.

Different rules from HyroTrader: STATIC drawdown floor at $4,500 (10% below initial,
does NOT trail with profits), 8% Phase 1 target, 5% Phase 2 target. Active enforcement
required: on daily-DD breach force-flat all positions and freeze equity until next
daily reset; on max-DD breach halt simulation.

The active simulator uses an equity-curve approximation. Limitation:
- BTC/ETH backtests are run independently and produce per-asset equity curves.
- Combined equity = btc_eq + eth_eq - initial. We do not have direct position-level
  control over individual trades during force-flat.
- Approximation: when daily-DD breach is detected at bar T, equity is "locked" at
  T's value for the rest of the day. At next daily reset, equity unlocks and resumes
  tracking deltas of the underlying combined-equity curve.
- This is exact when there are 0 breaches (paths identical to post-hoc). For breaches
  it under-estimates the realized loss (locked at breach value, but in reality post-
  breach periods would incur exit slippage / no recovery from subsequent winning trades).
- DOCUMENTED LIMITATION: if breaches occur, position-level simulation is needed for
  fully faithful reproduction.

Pre-registered gate (all 6 must pass):
  1. Phase 1: 0 max-DD breaches over OOS 2025+2026
  2. Phase 1: 0 daily-DD breaches over OOS 2025+2026
  3. Phase 1 reaches +8% (equity >= $5,400)
  4. Phase 2 (starting from Phase 1 completion timestamp, normalized to $5,000) reaches +5%
  5. >= 5 distinct trading days in each phase
  6. Combined Phase 1 + Phase 2 profit factor >= 1.6 at 10 bps
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.backtest.run_backtest import execute_backtest, load_config_payload


INITIAL_BALANCE = 5000.0
DAILY_DD_PCT = 5.0
MAX_DD_PCT = 10.0
PHASE1_TARGET_PCT = 8.0
PHASE2_TARGET_PCT = 5.0
PHASE1_MIN_TRADING_DAYS = 5
PHASE2_MIN_TRADING_DAYS = 5
PF_GATE = 1.6
DAILY_DD_LIMIT_USDT = INITIAL_BALANCE * DAILY_DD_PCT / 100.0
MAX_DD_FLOOR_USDT = INITIAL_BALANCE * (1.0 - MAX_DD_PCT / 100.0)
PHASE1_TARGET_USDT = INITIAL_BALANCE * (1.0 + PHASE1_TARGET_PCT / 100.0)
PHASE2_TARGET_USDT = INITIAL_BALANCE * (1.0 + PHASE2_TARGET_PCT / 100.0)


@dataclass
class SimulationResult:
    enforced_equity: pd.DataFrame
    phase1_completed: bool = False
    phase1_completion_ts: pd.Timestamp | None = None
    phase1_completion_equity: float | None = None
    phase2_completed: bool = False
    phase2_completion_ts: pd.Timestamp | None = None
    phase1_max_dd_breach_ts: pd.Timestamp | None = None
    phase1_daily_dd_breaches: list[dict[str, Any]] = field(default_factory=list)
    phase2_max_dd_breach_ts: pd.Timestamp | None = None
    phase2_daily_dd_breaches: list[dict[str, Any]] = field(default_factory=list)
    halted_ts: pd.Timestamp | None = None
    halt_reason: str | None = None


def _combine_equity(btc_equity: pd.DataFrame, eth_equity: pd.DataFrame) -> pd.DataFrame:
    btc = btc_equity[["timestamp", "equity"]].rename(columns={"equity": "btc_equity"})
    eth = eth_equity[["timestamp", "equity"]].rename(columns={"equity": "eth_equity"})
    btc["timestamp"] = pd.to_datetime(btc["timestamp"], utc=True, format="mixed")
    eth["timestamp"] = pd.to_datetime(eth["timestamp"], utc=True, format="mixed")
    merged = pd.merge_asof(
        btc.sort_values("timestamp"),
        eth.sort_values("timestamp"),
        on="timestamp",
        direction="backward",
    )
    merged["eth_equity"] = merged["eth_equity"].fillna(INITIAL_BALANCE)
    merged["combined_equity"] = merged["btc_equity"] + merged["eth_equity"] - INITIAL_BALANCE
    return merged[["timestamp", "combined_equity", "btc_equity", "eth_equity"]]


def simulate_active_enforcement(combined_equity: pd.DataFrame) -> SimulationResult:
    """Walk bar-by-bar with daily-DD force-flat + max-DD halt, plus phase transition.

    Phase 1: equity must stay above $4,500 floor and within $250 daily DD.
    On +8% hit ($5,400), record completion timestamp, normalize equity to $5,000,
    enter Phase 2.
    Phase 2: same DD rules, target +5% ($5,250 normalized).
    On any breach: record. Daily breach = lock equity for rest of UTC day; max breach = halt.
    """
    result = SimulationResult(enforced_equity=pd.DataFrame())
    if combined_equity.empty:
        return result

    df = combined_equity.copy().sort_values("timestamp").reset_index(drop=True)
    n = len(df)

    enforced = []
    raw_baseline = float(df["combined_equity"].iloc[0])
    last_unlocked_eq = float(df["combined_equity"].iloc[0])
    locked_until_day: pd.Timestamp | None = None
    current_phase = 1
    phase_offset = 0.0  # subtracted from raw equity to normalize phase 2 to $5,000
    current_day: pd.Timestamp | None = None
    day_start_eq: float | None = None

    for i in range(n):
        row = df.iloc[i]
        ts = pd.Timestamp(row["timestamp"])
        day = ts.floor("D")
        raw_eq_phase_adj = float(row["combined_equity"]) - phase_offset

        # Handle daily lock + reset
        if locked_until_day is not None and day == locked_until_day:
            # Equity frozen for rest of day; skip breach detection.
            enforced_eq = last_unlocked_eq
            enforced.append(
                {
                    "timestamp": ts,
                    "raw_equity": raw_eq_phase_adj + phase_offset,
                    "enforced_equity": enforced_eq,
                    "phase": current_phase,
                    "halted": False,
                    "locked": True,
                }
            )
            continue
        if locked_until_day is not None and day != locked_until_day:
            # Day rolled forward; unlock and re-baseline.
            raw_baseline = raw_eq_phase_adj
            locked_until_day = None
            current_day = None  # force re-snap of day_start_eq
            day_start_eq = None

        delta = raw_eq_phase_adj - raw_baseline
        enforced_eq = last_unlocked_eq + delta

        if current_day != day:
            current_day = day
            day_start_eq = enforced_eq

        max_dd_breach = enforced_eq < MAX_DD_FLOOR_USDT
        daily_dd_amount = (day_start_eq - enforced_eq) if day_start_eq is not None else 0.0
        daily_dd_breach = daily_dd_amount > DAILY_DD_LIMIT_USDT

        if max_dd_breach:
            if current_phase == 1:
                result.phase1_max_dd_breach_ts = ts
            else:
                result.phase2_max_dd_breach_ts = ts
            result.halted_ts = ts
            result.halt_reason = "max_dd_breach"
            enforced.append(
                {
                    "timestamp": ts,
                    "raw_equity": raw_eq_phase_adj + phase_offset,
                    "enforced_equity": enforced_eq,
                    "phase": current_phase,
                    "halted": True,
                }
            )
            break
        if daily_dd_breach:
            # Force-flat: lock equity for rest of UTC day at the breach value.
            breach_record = {
                "timestamp": ts,
                "phase": current_phase,
                "day_start_equity": day_start_eq,
                "breach_equity": enforced_eq,
                "daily_dd_usdt": daily_dd_amount,
            }
            if current_phase == 1:
                result.phase1_daily_dd_breaches.append(breach_record)
            else:
                result.phase2_daily_dd_breaches.append(breach_record)
            last_unlocked_eq = enforced_eq
            raw_baseline = raw_eq_phase_adj
            locked_until_day = day
        else:
            last_unlocked_eq = enforced_eq
            raw_baseline = raw_eq_phase_adj

        if current_phase == 1 and enforced_eq >= PHASE1_TARGET_USDT:
            result.phase1_completed = True
            result.phase1_completion_ts = ts
            result.phase1_completion_equity = enforced_eq
            current_phase = 2
            phase_offset = (raw_eq_phase_adj + phase_offset) - INITIAL_BALANCE
            raw_baseline = INITIAL_BALANCE
            last_unlocked_eq = INITIAL_BALANCE
            current_day = None
            day_start_eq = None
            locked_until_day = None
            enforced_eq = INITIAL_BALANCE

        if current_phase == 2 and enforced_eq >= PHASE2_TARGET_USDT:
            result.phase2_completed = True
            result.phase2_completion_ts = ts
            enforced.append(
                {
                    "timestamp": ts,
                    "raw_equity": raw_eq_phase_adj + phase_offset,
                    "enforced_equity": enforced_eq,
                    "phase": current_phase,
                    "halted": False,
                }
            )
            break

        enforced.append(
            {
                "timestamp": ts,
                "raw_equity": raw_eq_phase_adj + phase_offset,
                "enforced_equity": enforced_eq,
                "phase": current_phase,
                "halted": False,
            }
        )

    result.enforced_equity = pd.DataFrame(enforced)
    return result


def _trading_days(trades: pd.DataFrame, *, phase_start: pd.Timestamp | None, phase_end: pd.Timestamp | None) -> int:
    if trades.empty:
        return 0
    if "exit_time" not in trades.columns:
        return 0
    frame = trades.copy()
    frame["exit_time"] = pd.to_datetime(frame["exit_time"], utc=True, format="mixed", errors="coerce")
    frame = frame.dropna(subset=["exit_time"])
    if phase_start is not None:
        frame = frame[frame["exit_time"] >= phase_start]
    if phase_end is not None:
        frame = frame[frame["exit_time"] <= phase_end]
    return int(frame["exit_time"].dt.floor("D").nunique())


def _profit_factor(trades: pd.DataFrame, *, phase_start: pd.Timestamp | None, phase_end: pd.Timestamp | None) -> float:
    if trades.empty or "net_pnl" not in trades.columns:
        return 0.0
    frame = trades.copy()
    if "exit_time" in frame.columns:
        frame["exit_time"] = pd.to_datetime(frame["exit_time"], utc=True, format="mixed", errors="coerce")
        if phase_start is not None:
            frame = frame[frame["exit_time"] >= phase_start]
        if phase_end is not None:
            frame = frame[frame["exit_time"] <= phase_end]
    pos = float(frame.loc[frame["net_pnl"] > 0, "net_pnl"].sum())
    neg = float(frame.loc[frame["net_pnl"] < 0, "net_pnl"].sum())
    if neg == 0:
        return float("inf") if pos > 0 else 0.0
    return pos / abs(neg)


def evaluate_gate(
    sim: SimulationResult,
    btc_trades: pd.DataFrame,
    eth_trades: pd.DataFrame,
) -> dict[str, Any]:
    combined_trades = pd.concat([btc_trades, eth_trades], ignore_index=True)
    p1_end = sim.phase1_completion_ts
    p2_end = sim.phase2_completion_ts

    p1_days = _trading_days(combined_trades, phase_start=None, phase_end=p1_end)
    p2_days = _trading_days(combined_trades, phase_start=p1_end, phase_end=p2_end)
    pf_combined = _profit_factor(combined_trades, phase_start=None, phase_end=p2_end)

    gate = {
        "1_p1_max_dd_zero": {
            "value": 0 if sim.phase1_max_dd_breach_ts is None else 1,
            "threshold": 0,
            "pass": sim.phase1_max_dd_breach_ts is None,
        },
        "2_p1_daily_dd_zero": {
            "value": len(sim.phase1_daily_dd_breaches),
            "threshold": 0,
            "pass": len(sim.phase1_daily_dd_breaches) == 0,
        },
        "3_p1_target_reached": {
            "value": "yes" if sim.phase1_completed else "no",
            "threshold": "yes",
            "pass": sim.phase1_completed,
        },
        "4_p2_target_reached_no_breach": {
            "value": "yes" if (sim.phase2_completed and sim.phase2_max_dd_breach_ts is None and len(sim.phase2_daily_dd_breaches) == 0) else "no",
            "threshold": "yes",
            "pass": sim.phase2_completed and sim.phase2_max_dd_breach_ts is None and len(sim.phase2_daily_dd_breaches) == 0,
        },
        "5_min_trading_days_each_phase": {
            "value": f"p1={p1_days}, p2={p2_days}",
            "threshold": f">= {PHASE1_MIN_TRADING_DAYS} each",
            "pass": p1_days >= PHASE1_MIN_TRADING_DAYS and p2_days >= PHASE2_MIN_TRADING_DAYS,
        },
        "6_combined_pf_ge_1_6": {
            "value": round(pf_combined, 3),
            "threshold": PF_GATE,
            "pass": pf_combined >= PF_GATE,
        },
    }
    all_pass = all(item["pass"] for item in gate.values())
    return {
        "verdict": "PASS" if all_pass else "FAIL",
        "all_six_pass": all_pass,
        "n_failing": sum(1 for item in gate.values() if not item["pass"]),
        "gate": gate,
        "diagnostics": {
            "initial_balance": INITIAL_BALANCE,
            "max_dd_floor_usdt": MAX_DD_FLOOR_USDT,
            "daily_dd_limit_usdt": DAILY_DD_LIMIT_USDT,
            "phase1_target_usdt": PHASE1_TARGET_USDT,
            "phase2_target_usdt": PHASE2_TARGET_USDT,
            "phase1_completion_ts": str(sim.phase1_completion_ts) if sim.phase1_completion_ts else None,
            "phase1_completion_equity": sim.phase1_completion_equity,
            "phase2_completion_ts": str(sim.phase2_completion_ts) if sim.phase2_completion_ts else None,
            "halted_ts": str(sim.halted_ts) if sim.halted_ts else None,
            "halt_reason": sim.halt_reason,
            "n_phase1_daily_dd_breaches": len(sim.phase1_daily_dd_breaches),
            "n_phase2_daily_dd_breaches": len(sim.phase2_daily_dd_breaches),
            "n_phase1_trading_days": p1_days,
            "n_phase2_trading_days": p2_days,
            "combined_profit_factor": round(pf_combined, 3),
            "n_btc_trades": int(len(btc_trades)),
            "n_eth_trades": int(len(eth_trades)),
            "n_total_trades": int(len(combined_trades)),
        },
    }


def _write_verdict_md(result: dict[str, Any], output_dir: Path) -> None:
    diag = result["diagnostics"]
    lines = [
        f"# BTC+ETH Donchian-4h CFT 2-Phase Gate — **{result['verdict']}**",
        "",
        "Pre-registered single-shot test on CFT 2-Phase rules. Configuration was fixed BEFORE running. No parameter sweep. Active-enforcement simulator (force-flat on daily-DD breach; halt on max-DD breach).",
        "",
        "## Configuration",
        "",
        "- Universe: BTC + ETH (Bybit linear perps) simultaneous",
        "- Position size fraction: 0.20 each (total exposure 0.40)",
        "- Per-trade risk cap: 1.5% (mandatory stop)",
        "- Slippage: 10 bps, taker fee: 5 bps",
        "- Period: OOS 2025-01-01 → 2026-05-03",
        "- CFT rules: $5K starting balance, $4,500 STATIC max-DD floor, $250 (5%) daily-DD limit, +8% Phase 1 target, +5% Phase 2 target",
        "",
        "## Pre-registered gate (all 6 must PASS)",
        "",
        "| # | Condition | Threshold | Observed | Status |",
        "|---|---|---|---|---|",
    ]
    for key, item in result["gate"].items():
        lines.append(
            f"| {key.split('_')[0]} | {key.replace('_', ' ')} | {item['threshold']} | {item['value']} | "
            f"{'PASS' if item['pass'] else 'FAIL'} |"
        )
    lines.extend(
        [
            "",
            f"**Failing conditions: `{result['n_failing']}`**",
            "",
            "## Diagnostics",
            "",
            f"- Phase 1 completion: `{diag['phase1_completion_ts']}` at equity `{diag['phase1_completion_equity']}`",
            f"- Phase 2 completion: `{diag['phase2_completion_ts']}`",
            f"- Halt: `{diag['halted_ts']}` ({diag['halt_reason']})",
            f"- Daily-DD breaches: P1 `{diag['n_phase1_daily_dd_breaches']}`, P2 `{diag['n_phase2_daily_dd_breaches']}`",
            f"- Trading days: P1 `{diag['n_phase1_trading_days']}`, P2 `{diag['n_phase2_trading_days']}`",
            f"- Combined PF: `{diag['combined_profit_factor']}`",
            f"- Trades: BTC `{diag['n_btc_trades']}`, ETH `{diag['n_eth_trades']}`, total `{diag['n_total_trades']}`",
            "",
            "## Decision",
            "",
        ]
    )
    if result["all_six_pass"]:
        lines.append(
            "**All 6 gate conditions passed.** Per pre-registration: CFT 2-Phase becomes a deployable candidate. Next step: paper trading on live Bybit data for 1-2 months before purchasing the real challenge."
        )
    else:
        lines.append(
            f"**{result['n_failing']} gate condition(s) failed.** Per pre-registration: do NOT iterate sizing, do NOT switch to 1-phase, do NOT extend OOS window. Direction CLOSED."
        )
    (output_dir / "gate_verdict.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _load_run_artifacts(run_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    equity = pd.read_csv(run_dir / "equity_curve.csv")
    equity["timestamp"] = pd.to_datetime(equity["timestamp"], utc=True, format="mixed")
    trades = pd.read_csv(run_dir / "trades.csv")
    if not trades.empty and "exit_time" in trades.columns:
        trades["exit_time"] = pd.to_datetime(trades["exit_time"], utc=True, format="mixed", errors="coerce")
    return equity, trades


def run_gate(run_root: str = "runs/cft_two_phase_gate") -> dict[str, Any]:
    btc_config = Path("configs/multi_asset/btc_donchian_hyro_gate.yaml")
    eth_config = Path("configs/multi_asset/eth_donchian_hyro_gate.yaml")

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_dir = Path(run_root) / f"{timestamp}_cft_gate"
    output_dir.mkdir(parents=True, exist_ok=True)

    btc_payload = load_config_payload(btc_config)
    _, btc_run_dir = execute_backtest(btc_payload, run_root=str(output_dir / "btc_run"))
    eth_payload = load_config_payload(eth_config)
    _, eth_run_dir = execute_backtest(eth_payload, run_root=str(output_dir / "eth_run"))
    btc_equity, btc_trades = _load_run_artifacts(btc_run_dir)
    eth_equity, eth_trades = _load_run_artifacts(eth_run_dir)

    combined = _combine_equity(btc_equity, eth_equity)
    combined.to_csv(output_dir / "combined_equity.csv", index=False)
    btc_trades.to_csv(output_dir / "btc_trades.csv", index=False)
    eth_trades.to_csv(output_dir / "eth_trades.csv", index=False)

    sim = simulate_active_enforcement(combined)
    sim.enforced_equity.to_csv(output_dir / "enforced_equity.csv", index=False)

    result = evaluate_gate(sim, btc_trades, eth_trades)
    result["btc_run_dir"] = str(btc_run_dir)
    result["eth_run_dir"] = str(eth_run_dir)
    with (output_dir / "gate_result.json").open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2, default=str)
    _write_verdict_md(result, output_dir)
    print(f"CFT 2-Phase gate verdict: {result['verdict']}")
    print(f"Failing: {result['n_failing']}")
    print(f"Output: {output_dir}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-registered BTC+ETH Donchian CFT 2-Phase gate")
    parser.add_argument("--run-root", default="runs/cft_two_phase_gate")
    args = parser.parse_args()
    run_gate(run_root=args.run_root)


if __name__ == "__main__":
    main()
