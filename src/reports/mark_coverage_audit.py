from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.data.storage import load_klines, load_mark_klines
from src.features.indicators import TIMEFRAME_TO_DELTA
from src.reports.attribution import load_trades
from src.reports.common import MARK_PRICE_WARNING, write_markdown


def _coverage_frame(last_bars: pd.DataFrame, mark_bars: pd.DataFrame) -> pd.DataFrame:
    last = last_bars[["open_time", "open", "high", "low", "close"]].copy()
    last = last.rename(columns={"open_time": "timestamp"})
    mark = mark_bars[["open_time", "open", "high", "low", "close"]].copy()
    mark = mark.rename(
        columns={
            "open_time": "timestamp",
            "open": "mark_open",
            "high": "mark_high",
            "low": "mark_low",
            "close": "mark_close",
        }
    )
    merged = last.merge(mark, on="timestamp", how="left")
    merged["mark_exists"] = merged["mark_open"].notna()
    merged["missing_mark"] = ~merged["mark_exists"]
    merged["fallback"] = merged["missing_mark"]
    return merged


def _first_full_coverage_time(frame: pd.DataFrame) -> pd.Timestamp | None:
    if frame.empty:
        return None
    missing_mask = frame["missing_mark"].fillna(False).astype(bool)
    if not missing_mask.any():
        return pd.Timestamp(frame["timestamp"].iloc[0])
    last_missing_index = int(missing_mask[missing_mask].index.max())
    if last_missing_index >= len(frame) - 1:
        return None
    return pd.Timestamp(frame["timestamp"].iloc[last_missing_index + 1])


def _missing_streak_stats(frame: pd.DataFrame) -> tuple[int, int]:
    if frame.empty:
        return 0, 0
    missing = frame["missing_mark"].fillna(False).astype(bool).tolist()
    streaks: list[int] = []
    current = 0
    for value in missing:
        if value:
            current += 1
        elif current > 0:
            streaks.append(current)
            current = 0
    if current > 0:
        streaks.append(current)
    if not streaks:
        return 0, 0
    return int(max(streaks)), int(len(streaks))


def _load_run_signals(run_dir: Path) -> pd.DataFrame:
    path = run_dir / "signals.csv"
    if not path.exists():
        return pd.DataFrame()
    signals = pd.read_csv(path)
    if signals.empty:
        return signals
    signals["open_time"] = pd.to_datetime(signals["open_time"], utc=True, format="mixed")
    if "mark_price_fallback" in signals.columns:
        signals["mark_price_fallback"] = signals["mark_price_fallback"].fillna(False).astype(bool)
    else:
        signals["mark_price_fallback"] = False
    if "position_side" in signals.columns:
        signals["position_side"] = pd.to_numeric(signals["position_side"], errors="coerce").fillna(0.0)
    else:
        signals["position_side"] = 0.0
    return signals


def _count_fallback_in_windows(
    signals: pd.DataFrame,
    windows: list[tuple[pd.Timestamp, pd.Timestamp]],
) -> int:
    if signals.empty or not windows:
        return 0
    fallback = signals[signals["mark_price_fallback"]].copy()
    if fallback.empty:
        return 0
    matched = pd.Series(False, index=fallback.index)
    for start, end in windows:
        matched = matched | ((fallback["open_time"] >= start) & (fallback["open_time"] <= end))
    return int(matched.sum())


def _run_enrichment(
    frame: pd.DataFrame,
    run_dir: Path,
    timeframe: str,
    stop_diff_path: Path | None = None,
) -> dict[str, Any]:
    signals = _load_run_signals(run_dir)
    trades = load_trades(run_dir / "trades.csv") if (run_dir / "trades.csv").exists() else pd.DataFrame()
    if signals.empty:
        return {
            "fallback_bars_before_first_trade": None,
            "fallback_bars_during_open_positions": None,
            "fallback_bars_during_trades": None,
            "fallback_bars_during_stopped_trades": None,
            "fallback_bars_near_stop_events": None,
            "fallback_bars_in_top10_pnl_trades": None,
            "fallback_bars_in_top10_delta_trades": None,
        }

    fallback_signals = signals[signals["mark_price_fallback"]].copy()
    first_trade_time = None
    if not trades.empty and "entry_time" in trades.columns:
        first_trade_time = pd.to_datetime(trades["entry_time"], utc=True, format="mixed").min()
    fallback_before_first_trade = None
    if first_trade_time is not None:
        fallback_before_first_trade = int((fallback_signals["open_time"] < first_trade_time).sum())

    fallback_during_open_positions = int((signals["mark_price_fallback"] & (signals["position_side"] != 0)).sum())
    fallback_during_trades = fallback_during_open_positions

    stop_windows: list[tuple[pd.Timestamp, pd.Timestamp]] = []
    if not trades.empty and {"entry_time", "exit_time", "exit_reason"}.issubset(trades.columns):
        stop_trades = trades[trades["exit_reason"].fillna("").str.contains("stop", case=False)]
        for row in stop_trades.to_dict("records"):
            stop_windows.append((pd.Timestamp(row["entry_time"]), pd.Timestamp(row["exit_time"])))
    fallback_during_stopped_trades = _count_fallback_in_windows(signals, stop_windows)

    delta = TIMEFRAME_TO_DELTA.get(timeframe, TIMEFRAME_TO_DELTA["4h"])
    near_stop_windows: list[tuple[pd.Timestamp, pd.Timestamp]] = []
    if not trades.empty and {"exit_time", "exit_reason"}.issubset(trades.columns):
        stop_trades = trades[trades["exit_reason"].fillna("").str.contains("stop", case=False)]
        for exit_time in pd.to_datetime(stop_trades["exit_time"], utc=True, format="mixed").tolist():
            near_stop_windows.append((exit_time - delta, exit_time + delta))
    fallback_near_stop_events = _count_fallback_in_windows(signals, near_stop_windows)

    top10_pnl_windows: list[tuple[pd.Timestamp, pd.Timestamp]] = []
    if not trades.empty and {"entry_time", "exit_time", "net_pnl"}.issubset(trades.columns):
        top = trades.sort_values("net_pnl", ascending=False).head(10)
        for row in top.to_dict("records"):
            top10_pnl_windows.append((pd.Timestamp(row["entry_time"]), pd.Timestamp(row["exit_time"])))
    fallback_in_top10_pnl_trades = _count_fallback_in_windows(signals, top10_pnl_windows)

    fallback_in_top10_delta_trades = None
    if stop_diff_path is not None and stop_diff_path.exists():
        stop_diff = pd.read_csv(stop_diff_path)
        if not stop_diff.empty and {"entry_time", "last_exit_time", "mark_exit_time", "delta_pnl"}.issubset(stop_diff.columns):
            top_delta = stop_diff.reindex(stop_diff["delta_pnl"].abs().sort_values(ascending=False).index).head(10)
            windows: list[tuple[pd.Timestamp, pd.Timestamp]] = []
            for row in top_delta.to_dict("records"):
                start = pd.Timestamp(row["entry_time"])
                end = max(pd.Timestamp(row["last_exit_time"]), pd.Timestamp(row["mark_exit_time"]))
                windows.append((start, end))
            fallback_in_top10_delta_trades = _count_fallback_in_windows(signals, windows)

    return {
        "fallback_bars_before_first_trade": fallback_before_first_trade,
        "fallback_bars_during_open_positions": fallback_during_open_positions,
        "fallback_bars_during_trades": fallback_during_trades,
        "fallback_bars_during_stopped_trades": fallback_during_stopped_trades,
        "fallback_bars_near_stop_events": fallback_near_stop_events,
        "fallback_bars_in_top10_pnl_trades": fallback_in_top10_pnl_trades,
        "fallback_bars_in_top10_delta_trades": fallback_in_top10_delta_trades,
    }


def _build_summary(
    frame: pd.DataFrame,
    last_bars: pd.DataFrame,
    mark_bars: pd.DataFrame,
    *,
    run_dir: Path | None = None,
    timeframe: str,
    stop_diff_path: Path | None = None,
) -> dict[str, Any]:
    first_full = _first_full_coverage_time(frame)
    longest_streak, streak_count = _missing_streak_stats(frame)
    summary: dict[str, Any] = {
        "total_last_bars": int(len(last_bars)),
        "total_mark_bars": int(len(mark_bars)),
        "matched_bars": int(frame["mark_exists"].sum()),
        "missing_mark_bars": int(frame["missing_mark"].sum()),
        "fallback_bars": int(frame["fallback"].sum()),
        "first_mark_bar_time": (pd.Timestamp(mark_bars["open_time"].min()).isoformat() if not mark_bars.empty else None),
        "last_mark_bar_time": (pd.Timestamp(mark_bars["open_time"].max()).isoformat() if not mark_bars.empty else None),
        "first_full_coverage_time": (first_full.isoformat() if first_full is not None else None),
        "recommended_strict_start_date": (first_full.date().isoformat() if first_full is not None else None),
        "longest_missing_streak": longest_streak,
        "missing_streaks_count": streak_count,
    }
    if run_dir is not None:
        summary.update(_run_enrichment(frame, run_dir, timeframe, stop_diff_path=stop_diff_path))
    else:
        summary.update(
            {
                "fallback_bars_before_first_trade": None,
                "fallback_bars_during_open_positions": None,
                "fallback_bars_during_trades": None,
                "fallback_bars_during_stopped_trades": None,
                "fallback_bars_near_stop_events": None,
                "fallback_bars_in_top10_pnl_trades": None,
                "fallback_bars_in_top10_delta_trades": None,
            }
        )
    return summary


def _summary_lines(summary: dict[str, Any]) -> list[str]:
    strict_start = summary.get("recommended_strict_start_date")
    fallback_during_trades = summary.get("fallback_bars_during_trades")
    if fallback_during_trades is None:
        trade_impact_line = "Run-aware trade impact was not computed (no --run provided)."
    elif fallback_during_trades == 0:
        trade_impact_line = "Fallback bars appear to be outside active trade bars."
    else:
        trade_impact_line = f"Fallback bars intersected active trade bars: `{fallback_during_trades}`."

    trust_line = (
        "Full-sample mark replay should be treated as provisional until strict zero-fallback rerun is confirmed."
        if summary.get("fallback_bars", 0) > 0
        else "Coverage is fully aligned; full-sample mark replay can be treated as strict."
    )

    return [
        "# Mark Coverage Audit",
        "",
        f"- Total last bars: `{summary['total_last_bars']}`",
        f"- Total mark bars: `{summary['total_mark_bars']}`",
        f"- Matched bars: `{summary['matched_bars']}`",
        f"- Missing mark bars: `{summary['missing_mark_bars']}`",
        f"- Fallback bars: `{summary['fallback_bars']}`",
        f"- First mark bar: `{summary['first_mark_bar_time']}`",
        f"- Last mark bar: `{summary['last_mark_bar_time']}`",
        f"- First full coverage time: `{summary['first_full_coverage_time']}`",
        f"- Recommended strict start date: `{strict_start}`",
        f"- Longest missing streak: `{summary['longest_missing_streak']}` bars",
        f"- Missing streak count: `{summary['missing_streaks_count']}`",
        "",
        trade_impact_line,
        trust_line,
        "",
        "## Mark Price Limitation",
        "",
        MARK_PRICE_WARNING,
    ]


def default_output_dir(symbol: str, timeframe: str) -> Path:
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    return Path("runs") / f"mark_coverage_audit_{symbol}_{timeframe}_{timestamp}"


def run_mark_coverage_audit(
    *,
    symbol: str,
    timeframe: str,
    run_dir: Path | None = None,
    stop_diff_path: Path | None = None,
    output_dir: Path | None = None,
    last_klines_path: Path | None = None,
    mark_klines_path: Path | None = None,
) -> Path:
    last_path = last_klines_path or Path(f"data/raw/klines/{symbol}_{timeframe}.csv")
    mark_path = mark_klines_path or Path(f"data/raw/mark_klines/{symbol}_{timeframe}.csv")
    last_bars = load_klines(last_path)
    mark_bars = load_mark_klines(mark_path)
    frame = _coverage_frame(last_bars, mark_bars)
    summary = _build_summary(
        frame,
        last_bars,
        mark_bars,
        run_dir=run_dir,
        timeframe=timeframe,
        stop_diff_path=stop_diff_path,
    )

    destination = output_dir or default_output_dir(symbol, timeframe)
    destination.mkdir(parents=True, exist_ok=False)
    frame.to_csv(destination / "mark_coverage_audit.csv", index=False)
    with (destination / "mark_coverage_audit_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(destination / "summary.md", _summary_lines(summary))
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit mark-price coverage against last-price bars")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--timeframe", default="4h")
    parser.add_argument("--run")
    parser.add_argument("--stop-diff")
    parser.add_argument("--output-dir")
    parser.add_argument("--last-klines-path")
    parser.add_argument("--mark-klines-path")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None
    run_dir = Path(args.run) if args.run else None
    stop_diff = Path(args.stop_diff) if args.stop_diff else None
    last_path = Path(args.last_klines_path) if args.last_klines_path else None
    mark_path = Path(args.mark_klines_path) if args.mark_klines_path else None
    destination = run_mark_coverage_audit(
        symbol=args.symbol,
        timeframe=args.timeframe,
        run_dir=run_dir,
        stop_diff_path=stop_diff,
        output_dir=output_dir,
        last_klines_path=last_path,
        mark_klines_path=mark_path,
    )
    print(f"Mark coverage audit saved to {destination}")


if __name__ == "__main__":
    main()
