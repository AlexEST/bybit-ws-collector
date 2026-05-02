from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import yaml

from src.backtest.run_backtest import load_config_payload, run_backtest_from_frames
from src.challenge.hyro_rules import HyroChallengeRuleSet
from src.challenge.hyro_simulator import evaluate_challenge_window, generate_challenge_windows
from src.config_utils import normalize_config_payload
from src.data.source_resolver import resolve_data_source_paths
from src.data.storage import load_funding, load_klines, load_mark_klines
from src.reports.common import write_markdown
from src.research.common import slice_dataframe


def _load_base_data(config_payload: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame | None]:
    normalized = normalize_config_payload(resolve_data_source_paths(config_payload))
    data_cfg = normalized["data"]
    bars = load_klines(Path(data_cfg["klines_path"]), start=normalized.get("start"), end=normalized.get("end"))
    funding = load_funding(Path(data_cfg["funding_path"]), start=normalized.get("start"), end=normalized.get("end"))
    mark = None
    mark_path = data_cfg.get("mark_klines_path")
    if mark_path and Path(mark_path).exists():
        mark = load_mark_klines(Path(mark_path), start=normalized.get("start"), end=normalized.get("end"))
    return bars, funding, mark


def _windowed_payload(base_payload: dict[str, Any], start: pd.Timestamp, end: pd.Timestamp, run_name: str, initial_balance: float) -> dict[str, Any]:
    payload = dict(base_payload)
    payload["start"] = start.isoformat()
    payload["end"] = end.isoformat()
    payload.setdefault("report", {})
    payload["report"] = dict(payload["report"])
    payload["report"]["run_name"] = run_name
    payload.setdefault("execution", {})
    payload["execution"] = dict(payload["execution"])
    payload["execution"]["initial_cash"] = initial_balance
    return payload


def _plot_equity(equity: pd.DataFrame, output: Path) -> None:
    if equity.empty:
        return
    frame = equity.sort_values("timestamp")
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(frame["timestamp"], frame["equity"], label="Equity")
    ax.set_title("Equity")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)


def _plot_drawdown(equity: pd.DataFrame, output: Path) -> None:
    if equity.empty:
        return
    frame = equity.sort_values("timestamp").copy()
    frame["drawdown"] = frame["equity"] / frame["equity"].cummax() - 1.0
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(frame["timestamp"], frame["drawdown"], label="Drawdown")
    ax.set_title("Drawdown")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)


def _plot_daily_dd_usage(daily_dd: pd.DataFrame, output: Path) -> None:
    if daily_dd.empty:
        return
    frame = daily_dd.groupby("date", as_index=False).agg(max_daily_dd_usage_pct=("max_daily_dd_usage_pct", "max"))
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(frame["date"], frame["max_daily_dd_usage_pct"], label="Daily DD Usage")
    ax.axhline(1.0, color="red", linestyle="--", linewidth=1)
    ax.set_title("Daily DD Usage")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)


def _plot_target_progress(phase_results: pd.DataFrame, output: Path) -> None:
    if phase_results.empty:
        return
    frame = phase_results.copy()
    labels = (frame["window_id"] + ":" + frame["phase"]).tolist()
    x = list(range(len(labels)))
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.bar(x, frame["counted_profit_pct_target"].tolist())
    ax.axhline(1.0, color="green", linestyle="--", linewidth=1)
    ax.set_title("Counted Profit Progress")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=90)
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)


def _build_summary(rolling: pd.DataFrame, phase_results: pd.DataFrame, breaches: pd.DataFrame, rules: HyroChallengeRuleSet) -> dict[str, Any]:
    if rolling.empty:
        return {
            "account_size": rules.initial_balance,
            "phase1_target": rules.phase1.profit_target_usdt,
            "phase2_target": rules.phase2.profit_target_usdt,
            "daily_dd_limit": rules.initial_balance * rules.risk.daily_drawdown_pct,
            "max_loss_limit": rules.initial_balance * rules.risk.max_loss_pct,
            "max_risk_per_position": rules.initial_balance * rules.risk.max_risk_per_position_pct,
            "windows_tested": 0,
            "phase1_pass_rate": 0.0,
            "phase2_pass_rate": 0.0,
            "full_two_step_pass_rate": 0.0,
            "median_days_to_phase1": None,
            "median_days_to_phase2": None,
            "median_max_daily_dd_usage_pct": None,
            "median_max_loss_usage_pct": None,
            "rule_breach_rate": 0.0,
            "most_common_breach": None,
            "best_window_start": None,
            "worst_window_start": None,
        }

    p1 = rolling["phase1_pass"].mean()
    p2 = rolling["phase2_pass"].mean()
    full = rolling["full_pass"].mean()
    hard_rules = {
        "daily_drawdown_breach",
        "max_loss_breach",
        "max_risk_per_position_breach",
        "mandatory_stop_loss_breach",
        "invalid_stop_setup",
    }
    rule_breach_rate = float(rolling["breach_reason"].fillna("").isin(hard_rules).mean())
    most_common_breach = None
    if not breaches.empty and "rule" in breaches.columns:
        mode = breaches["rule"].mode()
        if not mode.empty:
            most_common_breach = str(mode.iloc[0])
    best_row = rolling.sort_values("total_return", ascending=False).iloc[0]
    worst_row = rolling.sort_values("total_return", ascending=True).iloc[0]

    return {
        "account_size": rules.initial_balance,
        "phase1_target": rules.phase1.profit_target_usdt,
        "phase2_target": rules.phase2.profit_target_usdt,
        "daily_dd_limit": rules.initial_balance * rules.risk.daily_drawdown_pct,
        "max_loss_limit": rules.initial_balance * rules.risk.max_loss_pct,
        "max_risk_per_position": rules.initial_balance * rules.risk.max_risk_per_position_pct,
        "windows_tested": int(len(rolling)),
        "phase1_pass_rate": float(p1),
        "phase2_pass_rate": float(p2),
        "full_two_step_pass_rate": float(full),
        "median_days_to_phase1": float(rolling["phase1_days_to_target"].dropna().median()) if rolling["phase1_days_to_target"].notna().any() else None,
        "median_days_to_phase2": float(rolling["phase2_days_to_target"].dropna().median()) if rolling["phase2_days_to_target"].notna().any() else None,
        "median_max_daily_dd_usage_pct": float(rolling["max_daily_dd_usage_pct"].median()),
        "median_max_loss_usage_pct": float(rolling["max_loss_usage_pct"].median()),
        "rule_breach_rate": rule_breach_rate,
        "most_common_breach": most_common_breach,
        "best_window_start": str(best_row["start"]),
        "worst_window_start": str(worst_row["start"]),
    }


def _summary_lines(summary: dict[str, Any], output_dir: Path) -> list[str]:
    return [
        "# HyroTrader Challenge Summary",
        "",
        f"- Account size: `{summary['account_size']}`",
        f"- Windows tested: `{summary['windows_tested']}`",
        f"- Phase 1 pass rate: `{summary['phase1_pass_rate']:.2%}`",
        f"- Phase 2 pass rate: `{summary['phase2_pass_rate']:.2%}`",
        f"- Full two-step pass rate: `{summary['full_two_step_pass_rate']:.2%}`",
        f"- Median max daily DD usage: `{summary['median_max_daily_dd_usage_pct']}`",
        f"- Median max loss usage: `{summary['median_max_loss_usage_pct']}`",
        f"- Rule breach rate: `{summary['rule_breach_rate']:.2%}`",
        f"- Most common breach: `{summary['most_common_breach']}`",
        "",
        f"Artifacts: `{output_dir}`",
    ]


def run_hyro_backtest(config_path: Path, run_root: str = "runs/hyrotrader") -> Path:
    payload = load_config_payload(config_path)
    return run_hyro_backtest_payload(payload, run_root=run_root)


def run_hyro_backtest_payload(payload: dict[str, Any], run_root: str = "runs/hyrotrader") -> Path:
    rules = HyroChallengeRuleSet.from_payload(payload)
    bars, funding, mark = _load_base_data(payload)

    if bars.empty:
        raise ValueError("No bars found for Hyro run")
    bars = bars.sort_values("open_time").reset_index(drop=True)
    start = pd.to_datetime(payload.get("start") or payload.get("data", {}).get("start") or bars["open_time"].iloc[0], utc=True)
    end = pd.to_datetime(payload.get("end") or payload.get("data", {}).get("end") or bars["open_time"].iloc[-1], utc=True)

    windows = generate_challenge_windows(
        start=start,
        end=end,
        mode=rules.simulation.mode,
        window_months=rules.simulation.window_months,
        step_months=rules.simulation.step_months,
    )
    if not windows:
        windows = [generate_challenge_windows(start=start, end=end, mode="continuous", window_months=0, step_months=0)[0]]

    output_name = payload.get("report", {}).get("output_name", "btc_bybit_hyro_5k")
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_dir = Path(run_root) / f"{timestamp}_{output_name}"
    output_dir.mkdir(parents=True, exist_ok=False)

    rolling_rows: list[dict[str, Any]] = []
    all_phase_results: list[pd.DataFrame] = []
    all_rule_breaches: list[pd.DataFrame] = []
    all_daily_dd: list[pd.DataFrame] = []
    all_profit_distribution: list[pd.DataFrame] = []
    all_valid_days: list[pd.DataFrame] = []
    all_trades: list[pd.DataFrame] = []
    all_equity: list[pd.DataFrame] = []

    for window in windows:
        warmup_start = window.start - pd.Timedelta(days=rules.simulation.warmup_days)
        bars_slice = slice_dataframe(bars, "open_time", warmup_start, window.end, end_inclusive=False)
        funding_slice = slice_dataframe(funding, "funding_time", warmup_start, window.end, end_inclusive=False)
        mark_slice = None
        if mark is not None:
            mark_slice = slice_dataframe(mark, "open_time", warmup_start, window.end, end_inclusive=False)
        if bars_slice.empty:
            continue

        scenario_payload = _windowed_payload(
            payload,
            start=window.start,
            end=window.end,
            run_name=f"hyro_{window.window_id}",
            initial_balance=rules.initial_balance,
        )
        _, result = run_backtest_from_frames(
            config_payload=scenario_payload,
            bars=bars_slice,
            funding=funding_slice,
            mark_bars=mark_slice,
            start_trading_at=window.start,
        )

        equity_eval = result.equity_curve.copy()
        equity_eval["timestamp"] = pd.to_datetime(equity_eval["timestamp"], utc=True, format="mixed")
        equity_eval = equity_eval[equity_eval["timestamp"] >= window.start].reset_index(drop=True)
        if equity_eval.empty:
            continue
        trades_eval = result.trades.copy()
        if not trades_eval.empty:
            trades_eval["entry_time"] = pd.to_datetime(trades_eval["entry_time"], utc=True, format="mixed")
            trades_eval = trades_eval[trades_eval["entry_time"] >= window.start].reset_index(drop=True)

        phase_results, breaches, daily_dd, valid_days, distribution = evaluate_challenge_window(
            equity_curve=equity_eval,
            trades=trades_eval,
            rules=rules,
        )
        phase_results["window_id"] = window.window_id
        breaches["window_id"] = window.window_id
        daily_dd["window_id"] = window.window_id
        valid_days["window_id"] = window.window_id
        distribution["window_id"] = window.window_id

        p1 = phase_results[phase_results["phase"] == rules.phase1.name]
        p2 = phase_results[phase_results["phase"] == rules.phase2.name]
        phase1_pass = bool(not p1.empty and bool(p1.iloc[0]["phase_pass"]))
        phase2_pass = bool(not p2.empty and bool(p2.iloc[0]["phase_pass"]))
        full_pass = bool(phase1_pass and phase2_pass)

        rolling_rows.append(
            {
                "window_id": window.window_id,
                "start": window.start.isoformat(),
                "end": window.end.isoformat(),
                "phase1_pass": phase1_pass,
                "phase2_pass": phase2_pass,
                "full_pass": full_pass,
                "phase1_days_to_target": p1.iloc[0]["phase_days_elapsed"] if phase1_pass and not p1.empty else pd.NA,
                "phase2_days_to_target": p2.iloc[0]["phase_days_elapsed"] if phase2_pass and not p2.empty else pd.NA,
                "max_equity": float(equity_eval["equity"].max()) if not equity_eval.empty else pd.NA,
                "min_equity": float(equity_eval["equity"].min()) if not equity_eval.empty else pd.NA,
                "max_daily_dd": float(daily_dd["max_daily_dd"].max()) if not daily_dd.empty else pd.NA,
                "max_daily_dd_usage_pct": float(daily_dd["max_daily_dd_usage_pct"].max()) if not daily_dd.empty else pd.NA,
                "max_loss_usage_pct": float(phase_results["max_loss_usage_pct"].max()) if not phase_results.empty else pd.NA,
                "valid_trading_days_phase1": int(p1.iloc[0]["valid_trading_days"]) if not p1.empty else 0,
                "valid_trading_days_phase2": int(p2.iloc[0]["valid_trading_days"]) if not p2.empty else 0,
                "profit_distribution_limited": bool(phase_results["profit_distribution_limited"].any()) if not phase_results.empty else False,
                "breach_reason": phase_results[phase_results["phase_fail"]]["breach_reason"].iloc[0]
                if not phase_results[phase_results["phase_fail"]].empty
                else "",
                "total_return": float(equity_eval["equity"].iloc[-1] / equity_eval["equity"].iloc[0] - 1.0) if len(equity_eval) > 1 else 0.0,
                "trades": int(len(trades_eval)),
                "winrate": float((trades_eval["net_pnl"] > 0).mean()) if not trades_eval.empty else 0.0,
                "profit_factor": float(
                    trades_eval.loc[trades_eval["net_pnl"] > 0, "net_pnl"].sum()
                    / abs(trades_eval.loc[trades_eval["net_pnl"] < 0, "net_pnl"].sum())
                )
                if not trades_eval.empty and (trades_eval["net_pnl"] < 0).any()
                else float("nan"),
                "fees_total": float(trades_eval["fees"].sum()) if "fees" in trades_eval.columns else 0.0,
                "funding_total": float(trades_eval["funding_pnl"].sum()) if "funding_pnl" in trades_eval.columns else 0.0,
            }
        )

        trades_export = trades_eval.copy()
        trades_export["window_id"] = window.window_id
        equity_export = equity_eval.copy()
        equity_export["window_id"] = window.window_id
        all_trades.append(trades_export)
        all_equity.append(equity_export)
        all_phase_results.append(phase_results)
        all_rule_breaches.append(breaches)
        all_daily_dd.append(daily_dd)
        all_profit_distribution.append(distribution)
        all_valid_days.append(valid_days)

    rolling_df = pd.DataFrame(rolling_rows)
    phase_df = pd.concat(all_phase_results, ignore_index=True) if all_phase_results else pd.DataFrame()
    breaches_df = pd.concat(all_rule_breaches, ignore_index=True) if all_rule_breaches else pd.DataFrame()
    daily_dd_df = pd.concat(all_daily_dd, ignore_index=True) if all_daily_dd else pd.DataFrame()
    distribution_df = pd.concat(all_profit_distribution, ignore_index=True) if all_profit_distribution else pd.DataFrame()
    valid_days_df = pd.concat(all_valid_days, ignore_index=True) if all_valid_days else pd.DataFrame()
    trades_df = pd.concat(all_trades, ignore_index=True) if all_trades else pd.DataFrame()
    equity_df = pd.concat(all_equity, ignore_index=True) if all_equity else pd.DataFrame()

    rolling_df.to_csv(output_dir / "rolling_windows.csv", index=False)
    phase_df.to_csv(output_dir / "phase_results.csv", index=False)
    breaches_df.to_csv(output_dir / "rule_breaches.csv", index=False)
    trades_df.to_csv(output_dir / "trades.csv", index=False)
    equity_df.to_csv(output_dir / "equity.csv", index=False)

    if not equity_df.empty:
        daily_equity = equity_df.copy()
        daily_equity["timestamp"] = pd.to_datetime(daily_equity["timestamp"], utc=True, format="mixed")
        daily_equity["date"] = daily_equity["timestamp"].dt.floor("D")
        daily_equity_summary = (
            daily_equity.groupby(["window_id", "date"], as_index=False).agg(
                start_equity=("equity", "first"),
                end_equity=("equity", "last"),
                peak_equity=("equity", "max"),
                trough_equity=("equity", "min"),
            )
        )
    else:
        daily_equity_summary = pd.DataFrame()

    daily_equity_summary.to_csv(output_dir / "daily_equity.csv", index=False)
    daily_dd_df.to_csv(output_dir / "daily_dd.csv", index=False)
    distribution_df.to_csv(output_dir / "profit_distribution.csv", index=False)
    valid_days_df.to_csv(output_dir / "valid_trading_days.csv", index=False)

    summary = _build_summary(rolling_df, phase_df, breaches_df, rules)
    with (output_dir / "hyro_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(output_dir / "hyro_summary.md", _summary_lines(summary, output_dir))
    with (output_dir / "config.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(payload, handle, sort_keys=False)

    plot_dir = output_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    first_window = None
    if not equity_df.empty:
        first_window = equity_df["window_id"].iloc[0]
    if first_window is not None:
        first_equity = equity_df[equity_df["window_id"] == first_window]
        _plot_equity(first_equity, plot_dir / "equity.png")
        _plot_drawdown(first_equity, plot_dir / "drawdown.png")
    _plot_daily_dd_usage(daily_dd_df, plot_dir / "daily_dd_usage.png")
    _plot_target_progress(phase_df, plot_dir / "target_progress.png")

    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run HyroTrader backtest challenge simulation")
    parser.add_argument("--config", default="configs/hyrotrader/btc_bybit_hyro_5k_conservative.yaml")
    parser.add_argument("--run-root", default="runs/hyrotrader")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = run_hyro_backtest(Path(args.config), run_root=args.run_root)
    print(f"Hyro artifacts saved to {output_dir}")


if __name__ == "__main__":
    main()
