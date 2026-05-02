from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.challenge.run_hyro_backtest import run_hyro_backtest_payload
from src.research.common import apply_overrides, iter_grid


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    return payload or {}


def _nested_get(payload: dict[str, Any], dotted_key: str, default: Any = None) -> Any:
    cursor: Any = payload
    for part in dotted_key.split("."):
        if not isinstance(cursor, dict) or part not in cursor:
            return default
        cursor = cursor[part]
    return cursor


def _window_rate_from_breaches(rolling: pd.DataFrame, breaches: pd.DataFrame, rule_name: str) -> float:
    if rolling.empty:
        return 0.0
    if breaches.empty:
        return 0.0
    affected_windows = breaches.loc[breaches["rule"] == rule_name, "window_id"].dropna().astype(str).unique()
    if len(affected_windows) == 0:
        return 0.0
    return float(len(affected_windows) / len(rolling))


def _read_combo_metrics(run_dir: Path) -> dict[str, Any]:
    summary_path = run_dir / "hyro_summary.json"
    rolling_path = run_dir / "rolling_windows.csv"
    breaches_path = run_dir / "rule_breaches.csv"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
    rolling = pd.read_csv(rolling_path) if rolling_path.exists() else pd.DataFrame()
    breaches = pd.read_csv(breaches_path) if breaches_path.exists() else pd.DataFrame()

    target_not_reached_rate = (
        float((rolling["breach_reason"].fillna("") == "target_not_reached").mean()) if "breach_reason" in rolling.columns and not rolling.empty else 0.0
    )
    return {
        "windows_tested": int(summary.get("windows_tested", len(rolling))),
        "phase1_pass_rate": float(summary.get("phase1_pass_rate", 0.0)),
        "phase2_pass_rate": float(summary.get("phase2_pass_rate", 0.0)),
        "full_two_step_pass_rate": float(summary.get("full_two_step_pass_rate", 0.0)),
        "rule_breach_rate": float(summary.get("rule_breach_rate", 0.0)),
        "target_not_reached_rate": target_not_reached_rate,
        "daily_dd_breach_rate": _window_rate_from_breaches(rolling, breaches, "daily_drawdown_breach"),
        "max_loss_breach_rate": _window_rate_from_breaches(rolling, breaches, "max_loss_breach"),
        "position_risk_breach_rate": _window_rate_from_breaches(rolling, breaches, "max_risk_per_position_breach"),
        "stop_loss_violation_rate": _window_rate_from_breaches(rolling, breaches, "mandatory_stop_loss_breach"),
        "median_days_to_phase1": float(rolling["phase1_days_to_target"].median()) if "phase1_days_to_target" in rolling.columns and rolling["phase1_days_to_target"].notna().any() else pd.NA,
        "median_days_to_phase2": float(rolling["phase2_days_to_target"].median()) if "phase2_days_to_target" in rolling.columns and rolling["phase2_days_to_target"].notna().any() else pd.NA,
        "median_max_daily_dd_usage_pct": float(rolling["max_daily_dd_usage_pct"].median()) if "max_daily_dd_usage_pct" in rolling.columns and not rolling.empty else pd.NA,
        "median_max_loss_usage_pct": float(rolling["max_loss_usage_pct"].median()) if "max_loss_usage_pct" in rolling.columns and not rolling.empty else pd.NA,
        "median_total_return": float(rolling["total_return"].median()) if "total_return" in rolling.columns and not rolling.empty else pd.NA,
        "median_trades": float(rolling["trades"].median()) if "trades" in rolling.columns and not rolling.empty else pd.NA,
        "median_profit_factor": float(rolling["profit_factor"].median()) if "profit_factor" in rolling.columns and rolling["profit_factor"].notna().any() else pd.NA,
    }


def _candidate_status(row: dict[str, Any]) -> str:
    full_rate = float(row.get("full_two_step_pass_rate", 0.0))
    breach_rate = float(row.get("rule_breach_rate", 1.0))
    if breach_rate > 0.15:
        return "rejected_for_challenge"
    if full_rate >= 0.15 and breach_rate <= 0.10:
        return "challenge_candidate"
    if full_rate >= 0.05 and breach_rate <= 0.15:
        return "challenge_candidate_with_caution"
    return "research_only"


def _expected_utility(row: dict[str, Any]) -> float:
    dd_usage = row.get("median_max_daily_dd_usage_pct")
    ml_usage = row.get("median_max_loss_usage_pct")
    dd_usage = float(dd_usage) if dd_usage is not pd.NA and pd.notna(dd_usage) else 0.0
    ml_usage = float(ml_usage) if ml_usage is not pd.NA and pd.notna(ml_usage) else 0.0
    return (
        float(row.get("full_two_step_pass_rate", 0.0)) * 100.0
        + float(row.get("phase1_pass_rate", 0.0)) * 20.0
        - float(row.get("rule_breach_rate", 0.0)) * 100.0
        - float(row.get("daily_dd_breach_rate", 0.0)) * 150.0
        - float(row.get("max_loss_breach_rate", 0.0)) * 150.0
        - max(0.0, dd_usage - 0.60) * 100.0
        - max(0.0, ml_usage - 0.50) * 100.0
    )


def _combo_descriptor(overrides: dict[str, Any], combo_payload: dict[str, Any]) -> dict[str, Any]:
    def pick(*keys: str, default: Any = pd.NA) -> Any:
        for key in keys:
            if key in overrides:
                return overrides[key]
            value = _nested_get(combo_payload, key, default=None)
            if value is not None:
                return value
        return default

    return {
        "risk_per_trade_pct": pick("portfolio.risk_per_trade_pct"),
        "max_leverage": pick("portfolio.max_leverage"),
        "donchian_n": pick("strategy.donchian_n", "strategy.donchian_window"),
        "atr_mult": pick("strategy.atr_mult", "strategy.atr_multiplier"),
        "window_months": pick("challenge_simulation.window_months"),
        "step_months": pick("challenge_simulation.step_months"),
        "daily_drawdown_mode": pick("challenge.daily_drawdown_mode", "rules.daily_drawdown_mode"),
        "signal_timeframe": pick("data.signal_timeframe", "timeframe"),
        "slippage_bps": pick("execution.slippage_bps"),
        "stop_extra_slippage_bps": pick("execution.stop_extra_slippage_bps"),
        "taker_fee_bps": pick("execution.taker_fee_bps"),
    }


def _summary_lines(df: pd.DataFrame, output_dir: Path) -> list[str]:
    if df.empty:
        return ["# Hyro Challenge Sweep", "", "No combinations were executed.", "", f"Artifacts: `{output_dir}`"]
    any_full = bool((df["full_two_step_pass_rate"] > 0.0).any())
    any_10 = bool((df["full_two_step_pass_rate"] >= 0.10).any())
    any_low_breach = bool((df["rule_breach_rate"] <= 0.10).any())
    best_full = df.sort_values("full_two_step_pass_rate", ascending=False).iloc[0]
    longest = df.groupby("window_months", as_index=False)["full_two_step_pass_rate"].mean().sort_values("full_two_step_pass_rate", ascending=False)
    lines = [
        "# Hyro Challenge Sweep",
        "",
        f"- Combos executed: `{len(df)}`",
        f"- Any combo with full pass rate > 0: `{any_full}`",
        f"- Any combo with full pass rate >= 10%: `{any_10}`",
        f"- Any combo with rule_breach_rate <= 10%: `{any_low_breach}`",
        f"- Best full pass rate combo: `{best_full['combo_id']}` with `{best_full['full_two_step_pass_rate']:.2%}`",
        f"- Best risk_per_trade_pct by full pass-rate: `{best_full['risk_per_trade_pct']}`",
        "",
        "Window length effect (mean full pass-rate):",
    ]
    for _, row in longest.iterrows():
        lines.append(f"- `{int(row['window_months'])}m`: `{row['full_two_step_pass_rate']:.2%}`")
    lines.extend(
        [
            "",
            "Interpretation:",
            "- If full pass-rate remains near zero across configs, BTC-only trend logic is too slow for this challenge format.",
            "- If only long windows (18m/24m) improve pass-rate, practical challenge feasibility is weak.",
            "",
            f"Artifacts: `{output_dir}`",
        ]
    )
    return lines


def run_hyro_sweep(config_path: Path) -> Path:
    sweep_payload = _load_yaml(config_path)
    base_config = Path(sweep_payload["base_config"])
    base_payload = _load_yaml(base_config)
    grid = sweep_payload["grid"]
    combos = iter_grid(grid)
    max_combos = sweep_payload.get("max_combos")
    if max_combos is not None:
        combos = combos[: int(max_combos)]

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_name = sweep_payload.get("report", {}).get("output_name", "challenge_sweep")
    output_dir = Path("runs/hyrotrader_sweeps") / f"{timestamp}_{output_name}"
    output_dir.mkdir(parents=True, exist_ok=False)
    combo_root = output_dir / "combo_runs"
    combo_root.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    total = len(combos)
    for index, overrides in enumerate(combos, start=1):
        combo_id = f"combo_{index:04d}"
        combo_payload = apply_overrides(base_payload, overrides)
        combo_payload.setdefault("report", {})
        combo_payload["report"] = dict(combo_payload["report"])
        combo_payload["report"]["output_name"] = combo_id
        combo_payload["report"]["run_name"] = combo_id

        print(f"[{index}/{total}] Running {combo_id}")
        row: dict[str, Any] = {"combo_id": combo_id}
        row.update(_combo_descriptor(overrides, combo_payload))
        row.update(overrides)
        try:
            run_dir = run_hyro_backtest_payload(combo_payload, run_root=str(combo_root))
            metrics = _read_combo_metrics(run_dir)
            row.update(metrics)
            row["run_dir"] = str(run_dir)
            row["run_error"] = ""
        except Exception as exc:  # noqa: BLE001
            row.update(
                {
                    "windows_tested": 0,
                    "phase1_pass_rate": 0.0,
                    "phase2_pass_rate": 0.0,
                    "full_two_step_pass_rate": 0.0,
                    "rule_breach_rate": 1.0,
                    "target_not_reached_rate": 0.0,
                    "daily_dd_breach_rate": 0.0,
                    "max_loss_breach_rate": 0.0,
                    "position_risk_breach_rate": 0.0,
                    "stop_loss_violation_rate": 0.0,
                    "median_days_to_phase1": pd.NA,
                    "median_days_to_phase2": pd.NA,
                    "median_max_daily_dd_usage_pct": pd.NA,
                    "median_max_loss_usage_pct": pd.NA,
                    "median_total_return": pd.NA,
                    "median_trades": pd.NA,
                    "median_profit_factor": pd.NA,
                }
            )
            row["run_dir"] = ""
            row["run_error"] = str(exc)
        row["expected_utility"] = _expected_utility(row)
        row["candidate_status"] = _candidate_status(row)
        rows.append(row)

    result_df = pd.DataFrame(rows)
    result_df.to_csv(output_dir / "sweep_results.csv", index=False)
    summary_csv_name = sweep_payload.get("report", {}).get("summary_csv_name")
    if summary_csv_name:
        result_df.to_csv(output_dir / str(summary_csv_name), index=False)

    by_full = result_df.sort_values("full_two_step_pass_rate", ascending=False).head(20)
    by_phase1 = result_df.sort_values("phase1_pass_rate", ascending=False).head(20)
    by_breach = result_df.sort_values("rule_breach_rate", ascending=True).head(20)
    by_utility = result_df.sort_values("expected_utility", ascending=False).head(20)
    by_full.to_csv(output_dir / "top_by_full_pass_rate.csv", index=False)
    by_phase1.to_csv(output_dir / "top_by_phase1_pass_rate.csv", index=False)
    by_breach.to_csv(output_dir / "top_by_low_breach_rate.csv", index=False)
    by_utility.to_csv(output_dir / "top_by_expected_utility.csv", index=False)

    (output_dir / "summary.md").write_text("\n".join(_summary_lines(result_df, output_dir)) + "\n", encoding="utf-8")
    with (output_dir / "config.snapshot.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(sweep_payload, handle, sort_keys=False)
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Hyro challenge pass-rate sweep")
    parser.add_argument("--config", default="configs/validation/hyro_btc_bybit_challenge_sweep.yaml")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = run_hyro_sweep(Path(args.config))
    print(f"Hyro sweep artifacts saved to {output_dir}")


if __name__ == "__main__":
    main()
