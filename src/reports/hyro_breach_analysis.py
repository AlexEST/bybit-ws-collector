from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import pandas as pd


def _load_run_config_context(run_dir: Path) -> tuple[float | None, str | None]:
    config_path = run_dir / "config.yaml"
    if not config_path.exists():
        return None, None
    try:
        import yaml

        payload = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    except Exception:  # noqa: BLE001
        return None, None
    risk = payload.get("portfolio", {}).get("risk_per_trade_pct")
    timeframe = payload.get("data", {}).get("signal_timeframe") or payload.get("timeframe")
    return (float(risk) if risk is not None else None), (str(timeframe) if timeframe is not None else None)


def _load_from_run(run_dir: Path) -> pd.DataFrame:
    rolling_path = run_dir / "rolling_windows.csv"
    breaches_path = run_dir / "rule_breaches.csv"
    if not rolling_path.exists():
        return pd.DataFrame()

    rolling = pd.read_csv(rolling_path)
    if rolling.empty:
        return pd.DataFrame()
    rolling["start"] = pd.to_datetime(rolling["start"], utc=True, errors="coerce")
    rolling["window_start"] = rolling["start"]
    rolling["year"] = rolling["window_start"].dt.year
    risk_per_trade_pct, timeframe = _load_run_config_context(run_dir)

    records: list[dict[str, Any]] = []
    windows_total = max(len(rolling), 1)
    for _, row in rolling.iterrows():
        reason = str(row.get("breach_reason", "") or "")
        if reason == "":
            continue
        records.append(
            {
                "breach_reason": reason,
                "phase": "phase1_or_phase2",
                "year": row.get("year"),
                "window_start": row.get("window_start"),
                "risk_per_trade_pct": risk_per_trade_pct,
                "timeframe": timeframe,
                "count": 1.0,
                "pct_of_windows": 1.0 / windows_total,
                "median_equity_at_breach": row.get("min_equity"),
                "median_daily_dd_usage_pct": row.get("max_daily_dd_usage_pct"),
                "median_max_loss_usage_pct": row.get("max_loss_usage_pct"),
                "median_trades_before_breach": row.get("trades"),
                "median_days_before_breach": row.get("phase1_days_to_target"),
            }
        )

    if breaches_path.exists():
        breaches = pd.read_csv(breaches_path)
        if not breaches.empty:
            breaches["timestamp"] = pd.to_datetime(breaches["timestamp"], utc=True, errors="coerce")
            breaches["year"] = breaches["timestamp"].dt.year
            rolling_lookup = rolling.set_index("window_id").to_dict(orient="index")
            for _, row in breaches.iterrows():
                window_id = row.get("window_id")
                rolling_row = rolling_lookup.get(window_id, {})
                records.append(
                    {
                        "breach_reason": str(row.get("rule", "")),
                        "phase": str(row.get("phase", "mixed")),
                        "year": row.get("year"),
                        "window_start": rolling_row.get("window_start"),
                        "risk_per_trade_pct": risk_per_trade_pct,
                        "timeframe": timeframe,
                        "count": 1.0,
                        "pct_of_windows": 1.0 / windows_total,
                        "median_equity_at_breach": row.get("equity"),
                        "median_daily_dd_usage_pct": rolling_row.get("max_daily_dd_usage_pct"),
                        "median_max_loss_usage_pct": rolling_row.get("max_loss_usage_pct"),
                        "median_trades_before_breach": rolling_row.get("trades"),
                        "median_days_before_breach": rolling_row.get("phase1_days_to_target"),
                    }
                )

    return pd.DataFrame(records)


def _load_from_sweep(sweep_dir: Path) -> pd.DataFrame:
    path = sweep_dir / "sweep_results.csv"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if df.empty:
        return df

    records: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        windows = float(row.get("windows_tested", 0.0) or 0.0)
        windows = windows if windows > 0 else 1.0
        risk = row.get("risk_per_trade_pct")
        timeframe = row.get("signal_timeframe", row.get("data.signal_timeframe", "4h"))
        for rate_col, reason in [
            ("target_not_reached_rate", "target_not_reached"),
            ("daily_dd_breach_rate", "daily_drawdown_breach"),
            ("max_loss_breach_rate", "max_loss_breach"),
            ("position_risk_breach_rate", "max_risk_per_position_breach"),
            ("stop_loss_violation_rate", "mandatory_stop_loss_breach"),
        ]:
            rate = float(row.get(rate_col, 0.0) or 0.0)
            if rate <= 0.0:
                continue
            records.append(
                {
                    "breach_reason": reason,
                    "phase": "mixed",
                    "year": pd.NA,
                    "window_start": pd.NA,
                    "risk_per_trade_pct": risk,
                    "timeframe": timeframe,
                    "count": rate * windows,
                    "pct_of_windows": rate,
                    "median_equity_at_breach": pd.NA,
                    "median_daily_dd_usage_pct": row.get("median_max_daily_dd_usage_pct"),
                    "median_max_loss_usage_pct": row.get("median_max_loss_usage_pct"),
                    "median_trades_before_breach": row.get("median_trades"),
                    "median_days_before_breach": row.get("median_days_to_phase1"),
                }
            )
    return pd.DataFrame(records)


def build_breach_analysis(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(
            columns=[
                "breach_reason",
                "phase",
                "year",
                "window_start",
                "risk_per_trade_pct",
                "timeframe",
                "count",
                "pct_of_windows",
                "median_equity_at_breach",
                "median_daily_dd_usage_pct",
                "median_max_loss_usage_pct",
                "median_trades_before_breach",
                "median_days_before_breach",
            ]
        )
    group_cols = [
        "breach_reason",
        "phase",
        "year",
        "window_start",
        "risk_per_trade_pct",
        "timeframe",
    ]
    for column in group_cols:
        if column not in frame.columns:
            frame[column] = pd.NA

    grouped = (
        frame.groupby(group_cols, dropna=False, as_index=False)
        .agg(
            count=("count", "sum"),
            pct_of_windows=("pct_of_windows", "mean"),
            median_equity_at_breach=("median_equity_at_breach", "median"),
            median_daily_dd_usage_pct=("median_daily_dd_usage_pct", "median"),
            median_max_loss_usage_pct=("median_max_loss_usage_pct", "median"),
            median_trades_before_breach=("median_trades_before_breach", "median"),
            median_days_before_breach=("median_days_before_breach", "median"),
        )
        .sort_values(["count", "pct_of_windows"], ascending=False)
        .reset_index(drop=True)
    )
    return grouped


def _summary_lines(summary: pd.DataFrame, output_dir: Path) -> list[str]:
    if summary.empty:
        return ["# Hyro Breach Analysis", "", "No breach rows found.", "", f"Artifacts: `{output_dir}`"]

    by_reason = summary.groupby("breach_reason", as_index=False).agg(
        count=("count", "sum"),
        pct_of_windows=("pct_of_windows", "mean"),
    )
    by_reason = by_reason.sort_values("count", ascending=False).reset_index(drop=True)
    top = by_reason.iloc[0]
    target_row = by_reason[by_reason["breach_reason"] == "target_not_reached"]
    target_rate = float(target_row["pct_of_windows"].iloc[0]) if not target_row.empty else 0.0

    lines = [
        "# Hyro Breach Analysis",
        "",
        f"- Most common reason: `{top['breach_reason']}`",
        f"- Target-not-reached mean rate: `{target_rate:.2%}`",
        "",
        "Interpretation:",
        "- If target_not_reached dominates, strategy is too slow for challenge format.",
        "- If daily_dd/max_loss dominates, risk is too high.",
        "- If profit-distribution dominates, gains are too uneven.",
        "",
        f"Artifacts: `{output_dir}`",
    ]
    return lines


def run_breach_analysis(run_path: Path) -> Path:
    frame = _load_from_run(run_path) if (run_path / "rolling_windows.csv").exists() else _load_from_sweep(run_path)
    summary = build_breach_analysis(frame)
    output_dir = run_path
    summary.to_csv(output_dir / "breach_analysis.csv", index=False)
    summary_text = "\n".join(_summary_lines(summary, output_dir)) + "\n"
    (output_dir / "summary.md").write_text(summary_text, encoding="utf-8")
    (output_dir / "breach_analysis_summary.md").write_text(summary_text, encoding="utf-8")
    return output_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build Hyro breach root-cause analysis")
    parser.add_argument("--run", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output = run_breach_analysis(Path(args.run))
    print(f"Breach analysis saved to {output}")


if __name__ == "__main__":
    main()
