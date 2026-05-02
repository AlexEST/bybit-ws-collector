from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.reports.common import write_markdown


def _load_frame(path: Path, time_column: str) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    frame = pd.read_csv(path)
    if frame.empty:
        return frame
    frame[time_column] = pd.to_datetime(frame[time_column], utc=True, format="mixed")
    return frame.sort_values(time_column).reset_index(drop=True)


def _coverage_gaps(series: pd.Series, expected_delta: pd.Timedelta) -> list[dict[str, Any]]:
    if series.empty:
        return []
    sorted_series = series.sort_values().reset_index(drop=True)
    diffs = sorted_series.diff()
    gaps = diffs[diffs > expected_delta]
    rows: list[dict[str, Any]] = []
    for index, delta in gaps.items():
        rows.append(
            {
                "gap_start": sorted_series.iloc[index - 1].isoformat(),
                "gap_end": sorted_series.iloc[index].isoformat(),
                "gap_hours": float(delta.total_seconds() / 3600.0),
            }
        )
    return rows


def _timeframe_to_delta(timeframe: str) -> pd.Timedelta:
    mapping = {
        "1h": pd.Timedelta(hours=1),
        "4h": pd.Timedelta(hours=4),
        "8h": pd.Timedelta(hours=8),
        "12h": pd.Timedelta(hours=12),
        "1d": pd.Timedelta(days=1),
    }
    if timeframe not in mapping:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    return mapping[timeframe]


def build_bybit_data_coverage_report(*, symbol: str, timeframe: str, data_root: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    expected_delta = _timeframe_to_delta(timeframe)
    last_path = data_root / "klines" / f"{symbol}_{timeframe}.csv"
    mark_path = data_root / "mark_klines" / f"{symbol}_{timeframe}.csv"
    funding_path = data_root / "funding" / f"{symbol}_funding.csv"

    last = _load_frame(last_path, "open_time")
    mark = _load_frame(mark_path, "open_time")
    funding = _load_frame(funding_path, "funding_time")

    if "source" not in last.columns and not last.empty:
        last["source"] = "last"
    if "source" not in mark.columns and not mark.empty:
        mark["source"] = "mark"
    if "source" not in funding.columns and not funding.empty:
        funding["source"] = "bybit"

    last_times = last[["open_time"]].drop_duplicates()
    mark_times = mark[["open_time"]].drop_duplicates()

    merged = last_times.merge(mark_times, on="open_time", how="outer", indicator=True).sort_values("open_time")
    merged["missing_mark"] = merged["_merge"] == "left_only"
    merged["missing_last"] = merged["_merge"] == "right_only"
    merged["matched"] = merged["_merge"] == "both"

    missing_mark = merged[merged["missing_mark"]]
    missing_last = merged[merged["missing_last"]]
    matched = merged[merged["matched"]]

    first_last = last["open_time"].min() if not last.empty else None
    first_mark = mark["open_time"].min() if not mark.empty else None
    first_funding = funding["funding_time"].min() if not funding.empty else None
    last_last = last["open_time"].max() if not last.empty else None
    last_mark = mark["open_time"].max() if not mark.empty else None
    last_funding = funding["funding_time"].max() if not funding.empty else None

    recommended_start = None
    if first_last is not None and first_mark is not None:
        recommended_start = max(first_last, first_mark)
    if recommended_start is not None and not funding.empty:
        recommended_start = max(recommended_start, first_funding.floor("D"))

    summary = {
        "symbol": symbol,
        "timeframe": timeframe,
        "first_last_price_kline": first_last.isoformat() if first_last is not None else None,
        "last_last_price_kline": last_last.isoformat() if last_last is not None else None,
        "first_mark_price_kline": first_mark.isoformat() if first_mark is not None else None,
        "last_mark_price_kline": last_mark.isoformat() if last_mark is not None else None,
        "first_funding_record": first_funding.isoformat() if first_funding is not None else None,
        "last_funding_record": last_funding.isoformat() if last_funding is not None else None,
        "last_bars_total": int(len(last_times)),
        "mark_bars_total": int(len(mark_times)),
        "matched_bars": int(len(matched)),
        "missing_mark_bars": int(len(missing_mark)),
        "missing_last_bars": int(len(missing_last)),
        "recommended_start_date": recommended_start.date().isoformat() if recommended_start is not None else None,
        "coverage_gaps_last": _coverage_gaps(last_times["open_time"], expected_delta),
        "coverage_gaps_mark": _coverage_gaps(mark_times["open_time"], expected_delta),
    }

    return merged.reset_index(drop=True), summary


def _summary_lines(summary: dict[str, Any], output_dir: Path) -> list[str]:
    lines = [
        "# Bybit Data Coverage",
        "",
        f"- Symbol: `{summary['symbol']}`",
        f"- Timeframe: `{summary['timeframe']}`",
        f"- First last-price kline: `{summary['first_last_price_kline']}`",
        f"- First mark-price kline: `{summary['first_mark_price_kline']}`",
        f"- First funding record: `{summary['first_funding_record']}`",
        f"- Matched bars: `{summary['matched_bars']}`",
        f"- Missing mark bars: `{summary['missing_mark_bars']}`",
        f"- Missing last bars: `{summary['missing_last_bars']}`",
        f"- Recommended start date: `{summary['recommended_start_date']}`",
        "",
        f"Artifacts: `{output_dir}`",
    ]
    return lines


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build Bybit data coverage report")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--timeframe", default="4h")
    parser.add_argument("--data-root", default="data/raw/bybit")
    parser.add_argument("--output-dir")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_dir = Path(args.output_dir) if args.output_dir else Path("runs") / f"bybit_data_coverage_{timestamp}_{args.symbol}_{args.timeframe}"
    output_dir.mkdir(parents=True, exist_ok=False)

    coverage, summary = build_bybit_data_coverage_report(
        symbol=args.symbol,
        timeframe=args.timeframe,
        data_root=Path(args.data_root),
    )
    coverage.to_csv(output_dir / "bybit_data_coverage.csv", index=False)
    with (output_dir / "bybit_data_coverage_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, sort_keys=True)
    write_markdown(output_dir / "summary.md", _summary_lines(summary, output_dir))
    print(f"Saved coverage artifacts to {output_dir}")


if __name__ == "__main__":
    main()
