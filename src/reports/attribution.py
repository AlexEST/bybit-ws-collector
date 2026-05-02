from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd


def load_trades(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Trades file not found: {path}")
    df = pd.read_csv(path)
    if df.empty:
        return df

    for column in ("entry_time", "exit_time"):
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], utc=True, format="mixed")

    for column in df.columns:
        if column in {"side", "exit_reason"}:
            continue
        if column in {"entry_time", "exit_time"}:
            continue
        converted = pd.to_numeric(df[column], errors="coerce")
        if converted.notna().any():
            df[column] = converted
    return df


def _safe_qcut(series: pd.Series, labels: list[str]) -> pd.Series:
    non_null = series.dropna()
    if non_null.nunique() < 2:
        return pd.Series(["single_bucket" if pd.notna(value) else pd.NA for value in series], index=series.index, dtype="object")
    try:
        return pd.qcut(series, q=len(labels), labels=labels, duplicates="drop")
    except ValueError:
        return pd.Series([pd.NA] * len(series), index=series.index, dtype="object")


def build_trade_attribution(trades: pd.DataFrame) -> pd.DataFrame:
    if trades.empty:
        return trades.copy()

    df = trades.copy()
    df["entry_year"] = df["entry_time"].dt.year
    df["entry_month"] = df["entry_time"].dt.strftime("%Y-%m")
    df["entry_quarter"] = (
        df["entry_time"].dt.year.astype(str)
        + "-Q"
        + (((df["entry_time"].dt.month - 1) // 3) + 1).astype(str)
    )
    df["holding_days"] = (df["exit_time"] - df["entry_time"]).dt.total_seconds() / 86_400.0
    df["duration_bucket"] = pd.cut(
        df["bars_held"],
        bins=[-1, 4, 12, 24, 48, 10_000],
        labels=["0_4", "5_12", "13_24", "25_48", "49_plus"],
    )
    df["net_pnl_pct_of_entry_notional"] = df["net_pnl"] / df["entry_notional"]
    df["fees_bps_of_entry_notional"] = df["fees"] / df["entry_notional"] * 10_000.0
    df["funding_bps_of_entry_notional"] = df["funding_pnl"] / df["entry_notional"] * 10_000.0
    df["giveback_pct"] = df["mfe_pct"] - df["return_pct"] if "mfe_pct" in df.columns else pd.NA
    df["stopped_after_positive_excursion"] = (
        (df["exit_reason"] == "atr_stop")
        & df.get("mfe_pct", pd.Series(index=df.index, dtype=float)).fillna(0.0).gt(0.0)
        & df["net_pnl"].lt(0.0)
    )

    if "entry_regime_state" in df.columns:
        df["entry_regime_label"] = df["entry_regime_state"].map({1: "bull", -1: "bear", 0: "flat"}).fillna("unknown")
    if "entry_atr_pct" in df.columns:
        df["entry_atr_bucket"] = _safe_qcut(
            df["entry_atr_pct"],
            labels=["atr_q1_low", "atr_q2", "atr_q3", "atr_q4_high"],
        )
    if "break_even_armed" in df.columns:
        df["break_even_armed"] = df["break_even_armed"].astype(bool)

    return df


def summarize_group(df: pd.DataFrame, group_column: str) -> pd.DataFrame:
    if df.empty or group_column not in df.columns:
        return pd.DataFrame()

    rows: list[dict[str, Any]] = []
    for group_value, group_df in df.groupby(group_column, dropna=False, observed=False):
        winners = group_df[group_df["net_pnl"] > 0.0]
        losers = group_df[group_df["net_pnl"] < 0.0]
        gross_profit = winners["net_pnl"].sum()
        gross_loss = losers["net_pnl"].sum()
        profit_factor = pd.NA if gross_loss == 0.0 else gross_profit / abs(gross_loss)
        rows.append(
            {
                group_column: group_value,
                "trades": len(group_df),
                "win_rate": float((group_df["net_pnl"] > 0.0).mean()),
                "total_net_pnl": float(group_df["net_pnl"].sum()),
                "avg_net_pnl": float(group_df["net_pnl"].mean()),
                "median_net_pnl": float(group_df["net_pnl"].median()),
                "avg_return_pct": float(group_df["return_pct"].mean()),
                "avg_bars_held": float(group_df["bars_held"].mean()),
                "total_fees": float(group_df["fees"].sum()),
                "total_funding_pnl": float(group_df["funding_pnl"].sum()),
                "profit_factor": profit_factor,
            }
        )
        if "mfe_pct" in group_df.columns:
            rows[-1]["avg_mfe_pct"] = float(group_df["mfe_pct"].mean())
        if "mae_pct" in group_df.columns:
            rows[-1]["avg_mae_pct"] = float(group_df["mae_pct"].mean())
        if "entry_atr_pct" in group_df.columns:
            rows[-1]["avg_entry_atr_pct"] = float(group_df["entry_atr_pct"].mean())
    return pd.DataFrame(rows).sort_values(group_column).reset_index(drop=True)


def build_attribution_summary(df: pd.DataFrame) -> dict[str, Any]:
    if df.empty:
        return {
            "trades": 0,
            "total_net_pnl": 0.0,
            "total_fees": 0.0,
            "total_funding_pnl": 0.0,
        }

    summary: dict[str, Any] = {
        "trades": int(len(df)),
        "total_net_pnl": float(df["net_pnl"].sum()),
        "total_gross_pnl": float(df["gross_pnl"].sum()),
        "total_fees": float(df["fees"].sum()),
        "total_funding_pnl": float(df["funding_pnl"].sum()),
        "win_rate": float((df["net_pnl"] > 0.0).mean()),
        "avg_return_pct": float(df["return_pct"].mean()),
        "avg_bars_held": float(df["bars_held"].mean()),
        "median_bars_held": float(df["bars_held"].median()),
        "worst_trade_net_pnl": float(df["net_pnl"].min()),
        "best_trade_net_pnl": float(df["net_pnl"].max()),
        "avg_funding_events": float(df["funding_events"].mean()) if "funding_events" in df.columns else 0.0,
    }
    if "mfe_pct" in df.columns:
        summary["avg_mfe_pct"] = float(df["mfe_pct"].mean())
        summary["avg_mae_pct"] = float(df["mae_pct"].mean())
        summary["avg_giveback_pct"] = float((df["mfe_pct"] - df["return_pct"]).mean())
    if "entry_scale_factor" in df.columns:
        summary["avg_entry_scale_factor"] = float(df["entry_scale_factor"].mean())
    if "stopped_after_positive_excursion" in df.columns:
        summary["stopped_after_positive_excursion_rate"] = float(df["stopped_after_positive_excursion"].mean())
    if "break_even_armed" in df.columns:
        summary["break_even_armed_rate"] = float(df["break_even_armed"].mean())
    return summary


def save_attribution_artifacts(trades: pd.DataFrame, run_dir: Path) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    attribution = build_trade_attribution(trades)
    attribution.to_csv(run_dir / "trade_attribution.csv", index=False)

    summary = build_attribution_summary(attribution)
    with (run_dir / "attribution_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)

    summarize_group(attribution, "side").to_csv(run_dir / "attribution_by_side.csv", index=False)
    summarize_group(attribution, "entry_year").to_csv(run_dir / "attribution_by_entry_year.csv", index=False)
    summarize_group(attribution, "entry_month").to_csv(run_dir / "attribution_by_entry_month.csv", index=False)
    summarize_group(attribution, "duration_bucket").to_csv(run_dir / "attribution_by_duration_bucket.csv", index=False)
    summarize_group(attribution, "exit_reason").to_csv(run_dir / "attribution_by_exit_reason.csv", index=False)

    if "entry_regime_label" in attribution.columns:
        summarize_group(attribution, "entry_regime_label").to_csv(run_dir / "attribution_by_regime.csv", index=False)
    if "entry_atr_bucket" in attribution.columns:
        summarize_group(attribution, "entry_atr_bucket").to_csv(run_dir / "attribution_by_entry_atr_bucket.csv", index=False)

    if not attribution.empty and "net_pnl" in attribution.columns:
        attribution.nsmallest(min(len(attribution), 10), "net_pnl").to_csv(run_dir / "worst_trades.csv", index=False)
        attribution.nlargest(min(len(attribution), 10), "net_pnl").to_csv(run_dir / "best_trades.csv", index=False)
    else:
        pd.DataFrame().to_csv(run_dir / "worst_trades.csv", index=False)
        pd.DataFrame().to_csv(run_dir / "best_trades.csv", index=False)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate trade attribution artifacts for an existing run directory")
    parser.add_argument("--run-dir", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    run_dir = Path(args.run_dir)
    trades = load_trades(run_dir / "trades.csv")
    save_attribution_artifacts(trades, run_dir)
    print(f"Attribution artifacts saved to {run_dir}")


if __name__ == "__main__":
    main()
