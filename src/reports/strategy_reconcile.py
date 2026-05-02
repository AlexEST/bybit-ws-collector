from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.attribution import load_trades
from src.reports.common import MARK_PRICE_WARNING, load_json_file, load_timeframe_delta, write_markdown
from src.reports.trade_compare import match_trades


def _load_equity_curve(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    frame = pd.read_csv(path)
    if frame.empty:
        return frame
    if "timestamp" in frame.columns:
        frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    return frame


def _key_of(value: Any) -> str:
    if pd.isna(value):
        return ""
    try:
        number = float(value)
        if number.is_integer():
            return str(int(number))
    except (TypeError, ValueError):
        pass
    return str(value)


def _attach_match_key(trades: pd.DataFrame) -> pd.DataFrame:
    frame = trades.copy()
    if "symbol" not in frame.columns:
        frame["symbol"] = "BTCUSDT"
    if "trade_id" in frame.columns:
        frame["_match_key"] = frame["trade_id"].map(_key_of)
    else:
        frame["_match_key"] = frame.index.map(lambda index: f"idx_{index}")
    return frame


def _load_metrics(run_dir: Path, trades: pd.DataFrame, equity_curve: pd.DataFrame) -> dict[str, float]:
    metrics_path = run_dir / "metrics.json"
    if metrics_path.exists():
        metrics = load_json_file(metrics_path)
    else:
        metrics = {}
    if "fees_total" not in metrics and "fees" in trades.columns:
        metrics["fees_total"] = float(trades["fees"].sum())
    if "funding_total" not in metrics and "funding_pnl" in trades.columns:
        metrics["funding_total"] = float(trades["funding_pnl"].sum())
    if "final_equity" not in metrics and not equity_curve.empty:
        metrics["final_equity"] = float(equity_curve["equity"].iloc[-1])
    if "initial_equity" not in metrics and not equity_curve.empty:
        metrics["initial_equity"] = float(equity_curve["equity"].iloc[0])
    if "avg_exposure" not in metrics and "exposure_notional" in equity_curve.columns:
        metrics["avg_exposure"] = float((equity_curve["exposure_notional"] > 0.0).mean())
    return metrics


def _position_sizing_delta_estimate(comparison: pd.DataFrame, baseline_trades: pd.DataFrame, defensive_trades: pd.DataFrame) -> float:
    if comparison.empty:
        return 0.0
    baseline_lookup = baseline_trades.set_index("_match_key")
    defensive_lookup = defensive_trades.set_index("_match_key")
    delta = 0.0
    for row in comparison.to_dict("records"):
        baseline_key = _key_of(row.get("baseline_trade_id"))
        defensive_key = _key_of(row.get("defensive_trade_id"))
        if baseline_key == "" or defensive_key == "":
            continue
        if baseline_key not in baseline_lookup.index or defensive_key not in defensive_lookup.index:
            continue
        baseline_trade = baseline_lookup.loc[baseline_key]
        defensive_trade = defensive_lookup.loc[defensive_key]
        if "entry_notional" not in baseline_trade or "entry_notional" not in defensive_trade:
            continue
        baseline_notional = baseline_trade["entry_notional"]
        defensive_notional = defensive_trade["entry_notional"]
        baseline_net = baseline_trade.get("net_pnl")
        if pd.isna(baseline_notional) or pd.isna(defensive_notional) or pd.isna(baseline_net):
            continue
        if float(baseline_notional) == 0.0:
            continue
        baseline_return_on_notional = float(baseline_net) / float(baseline_notional)
        delta += baseline_return_on_notional * (float(defensive_notional) - float(baseline_notional))
    return float(delta)


def _linearized_delta_estimate(
    baseline_equity: pd.DataFrame,
    defensive_equity: pd.DataFrame,
    initial_equity: float,
) -> float:
    if baseline_equity.empty or defensive_equity.empty:
        return 0.0
    merged = baseline_equity.merge(defensive_equity, on="timestamp", how="inner", suffixes=("_baseline", "_defensive"))
    if merged.empty:
        return 0.0
    baseline_returns = merged["equity_baseline"].pct_change().fillna(0.0)
    defensive_returns = merged["equity_defensive"].pct_change().fillna(0.0)
    return float(initial_equity * (defensive_returns - baseline_returns).sum())


def build_reconciliation(
    baseline_run: Path,
    defensive_run: Path,
    *,
    entry_tolerance_bars: int,
) -> tuple[pd.DataFrame, dict[str, Any], pd.DataFrame]:
    baseline_trades = _attach_match_key(load_trades(baseline_run / "trades.csv"))
    defensive_trades = _attach_match_key(load_trades(defensive_run / "trades.csv"))
    baseline_equity = _load_equity_curve(baseline_run / "equity_curve.csv")
    defensive_equity = _load_equity_curve(defensive_run / "equity_curve.csv")
    baseline_metrics = _load_metrics(baseline_run, baseline_trades, baseline_equity)
    defensive_metrics = _load_metrics(defensive_run, defensive_trades, defensive_equity)

    baseline_delta = load_timeframe_delta(baseline_run)
    defensive_delta = load_timeframe_delta(defensive_run)
    tolerance = max(baseline_delta, defensive_delta) * int(entry_tolerance_bars)
    comparison, comparison_summary = match_trades(
        baseline_trades=baseline_trades,
        defensive_trades=defensive_trades,
        entry_tolerance=tolerance,
    )

    matched_baseline_keys = {_key_of(value) for value in comparison["baseline_trade_id"]} if not comparison.empty else set()
    matched_defensive_keys = {_key_of(value) for value in comparison["defensive_trade_id"]} if not comparison.empty else set()
    unmatched_baseline = baseline_trades[~baseline_trades["_match_key"].isin(matched_baseline_keys)].copy()
    unmatched_defensive = defensive_trades[~defensive_trades["_match_key"].isin(matched_defensive_keys)].copy()

    total_delta_equity = float(defensive_metrics["final_equity"] - baseline_metrics["final_equity"])
    matched_trade_delta_pnl = float(comparison["delta_net_pnl"].sum()) if not comparison.empty else 0.0
    unmatched_baseline_pnl_raw = float(unmatched_baseline["net_pnl"].sum()) if "net_pnl" in unmatched_baseline.columns else 0.0
    unmatched_defensive_pnl_raw = float(unmatched_defensive["net_pnl"].sum()) if "net_pnl" in unmatched_defensive.columns else 0.0
    unmatched_baseline_pnl = -unmatched_baseline_pnl_raw
    unmatched_defensive_pnl = unmatched_defensive_pnl_raw
    trade_selection_delta = matched_trade_delta_pnl + unmatched_baseline_pnl + unmatched_defensive_pnl

    fees_delta = float(defensive_metrics.get("fees_total", 0.0) - baseline_metrics.get("fees_total", 0.0))
    funding_delta = float(defensive_metrics.get("funding_total", 0.0) - baseline_metrics.get("funding_total", 0.0))
    exposure_delta = float(defensive_metrics.get("avg_exposure", 0.0) - baseline_metrics.get("avg_exposure", 0.0))
    position_sizing_delta_estimate = _position_sizing_delta_estimate(comparison, baseline_trades, defensive_trades)

    initial_equity = float(baseline_metrics.get("initial_equity", baseline_metrics.get("final_equity", 0.0)))
    linearized_delta = _linearized_delta_estimate(baseline_equity, defensive_equity, initial_equity)
    compounding_delta_estimate = total_delta_equity - linearized_delta
    residual_unexplained_delta = total_delta_equity - (
        trade_selection_delta + position_sizing_delta_estimate + compounding_delta_estimate
    )

    summary = {
        "total_delta_equity": total_delta_equity,
        "matched_trade_delta_pnl": matched_trade_delta_pnl,
        "unmatched_baseline_pnl": unmatched_baseline_pnl,
        "unmatched_baseline_pnl_raw": unmatched_baseline_pnl_raw,
        "unmatched_defensive_pnl": unmatched_defensive_pnl,
        "unmatched_defensive_pnl_raw": unmatched_defensive_pnl_raw,
        "fees_delta": fees_delta,
        "funding_delta": funding_delta,
        "position_sizing_delta_estimate": position_sizing_delta_estimate,
        "exposure_delta": exposure_delta,
        "compounding_delta_estimate": compounding_delta_estimate,
        "residual_unexplained_delta": residual_unexplained_delta,
        "trade_selection_delta": trade_selection_delta,
        "linearized_delta_estimate": linearized_delta,
        "matched_trades": int(comparison_summary["matched_trades"]),
        "unmatched_baseline_trades": int(comparison_summary["unmatched_baseline_trades"]),
        "unmatched_defensive_trades": int(comparison_summary["unmatched_defensive_trades"]),
    }
    rows = [
        {"component": "total_delta_equity", "value": total_delta_equity, "notes": "defensive_final_equity - baseline_final_equity"},
        {"component": "matched_trade_delta_pnl", "value": matched_trade_delta_pnl, "notes": "sum(defensive-baseline) over matched trades"},
        {"component": "unmatched_baseline_pnl", "value": unmatched_baseline_pnl, "notes": "signed contribution, defensive lacks these baseline trades"},
        {"component": "unmatched_defensive_pnl", "value": unmatched_defensive_pnl, "notes": "signed contribution, extra defensive trades"},
        {"component": "fees_delta", "value": fees_delta, "notes": "diagnostic only, already embedded in net pnl"},
        {"component": "funding_delta", "value": funding_delta, "notes": "diagnostic only, already embedded in net pnl"},
        {"component": "position_sizing_delta_estimate", "value": position_sizing_delta_estimate, "notes": "approx from matched trade notional differences"},
        {"component": "exposure_delta", "value": exposure_delta, "notes": "average exposure difference (notional on/off rate)"},
        {"component": "compounding_delta_estimate", "value": compounding_delta_estimate, "notes": "actual delta minus linearized bar-return delta"},
        {"component": "residual_unexplained_delta", "value": residual_unexplained_delta, "notes": "remaining difference after additive approximation"},
    ]
    breakdown = pd.DataFrame(rows)
    return breakdown, summary, comparison


def _summary_lines(summary: dict[str, Any]) -> list[str]:
    trade_delta = summary["matched_trade_delta_pnl"]
    total_delta = summary["total_delta_equity"]
    holdout_vs_trade_explanation = (
        "Holdout can still look better for defensive even with negative matched-trade delta when unmatched defensive trades and path-dependent compounding contribute enough positive PnL."
        if trade_delta < 0.0
        else "Matched-trade delta is not negative, so holdout and trade-level views are directionally aligned."
    )
    lines = [
        "# Strategy Reconciliation",
        "",
        f"- Total equity delta (defensive - baseline): `{total_delta:.2f}`",
        f"- Matched trade delta: `{summary['matched_trade_delta_pnl']:.2f}`",
        f"- Unmatched baseline contribution: `{summary['unmatched_baseline_pnl']:.2f}`",
        f"- Unmatched defensive contribution: `{summary['unmatched_defensive_pnl']:.2f}`",
        f"- Position sizing delta estimate: `{summary['position_sizing_delta_estimate']:.2f}`",
        f"- Fees delta: `{summary['fees_delta']:.2f}`",
        f"- Funding delta: `{summary['funding_delta']:.2f}`",
        f"- Exposure delta: `{summary['exposure_delta']:.4f}`",
        f"- Compounding delta estimate: `{summary['compounding_delta_estimate']:.2f}`",
        f"- Residual unexplained delta: `{summary['residual_unexplained_delta']:.2f}`",
        "",
        holdout_vs_trade_explanation,
        "Unmatched trades explain whether the overlay changes trade participation beyond one-to-one matched entries.",
        "Position sizing and exposure deltas indicate how risk overlays changed capital deployment, which can dominate small matched-trade differences.",
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]
    return lines


def default_output_dir(baseline_run: Path, defensive_run: Path) -> Path:
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    return Path("runs") / f"reconcile_{baseline_run.name}_vs_{defensive_run.name}_{timestamp}"


def run_strategy_reconcile(
    baseline_run: Path,
    defensive_run: Path,
    *,
    entry_tolerance_bars: int,
    output_dir: Path | None = None,
) -> Path:
    breakdown, summary, comparison = build_reconciliation(
        baseline_run=baseline_run,
        defensive_run=defensive_run,
        entry_tolerance_bars=entry_tolerance_bars,
    )
    destination = output_dir or default_output_dir(baseline_run, defensive_run)
    destination.mkdir(parents=True, exist_ok=False)
    breakdown.to_csv(destination / "reconciliation.csv", index=False)
    comparison.to_csv(destination / "matched_trades_snapshot.csv", index=False)
    with (destination / "reconciliation_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(destination / "summary.md", _summary_lines(summary))
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Reconcile baseline vs defensive equity and trade-level deltas")
    parser.add_argument("--baseline-run", required=True)
    parser.add_argument("--defensive-run", required=True)
    parser.add_argument("--entry-tolerance-bars", type=int, default=1)
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    destination = run_strategy_reconcile(
        baseline_run=Path(args.baseline_run),
        defensive_run=Path(args.defensive_run),
        entry_tolerance_bars=args.entry_tolerance_bars,
        output_dir=output_dir,
    )
    print(f"Reconciliation artifacts saved to {destination}")


if __name__ == "__main__":
    main()
