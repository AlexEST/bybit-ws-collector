from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.data.bybit.bybit_client import BybitPublicClient
from src.data.bybit.bybit_storage import normalize_bybit_kline_rows, parse_timeframes, parse_timestamp, save_bybit_klines, to_bybit_interval


def fetch_bybit_klines_history(
    *,
    symbol: str,
    timeframe: str,
    start: str | None,
    end: str | None,
    category: str = "linear",
    client: BybitPublicClient | None = None,
) -> pd.DataFrame:
    client = client or BybitPublicClient()
    interval = to_bybit_interval(timeframe)
    start_ms = parse_timestamp(start)
    end_ms = parse_timestamp(end) or int(pd.Timestamp.now(tz="UTC").timestamp() * 1000)
    cursor_end = end_ms
    prev_oldest: int | None = None
    batches: list[pd.DataFrame] = []

    while True:
        rows = client.get_klines(
            category=category,
            symbol=symbol,
            interval=interval,
            start=start_ms,
            end=cursor_end,
            limit=1000,
        )
        if not rows:
            break
        frame = normalize_bybit_kline_rows(rows, symbol=symbol, timeframe=timeframe, source="last")
        batches.append(frame)
        oldest_ms = int(frame["open_time"].iloc[0].timestamp() * 1000)
        if start_ms is not None and oldest_ms <= start_ms:
            break
        if len(rows) < 1000:
            break
        if prev_oldest is not None and oldest_ms >= prev_oldest:
            break
        prev_oldest = oldest_ms
        cursor_end = oldest_ms - 1
        if start_ms is not None and cursor_end < start_ms:
            break
        client.polite_sleep()

    if not batches:
        return normalize_bybit_kline_rows([], symbol=symbol, timeframe=timeframe, source="last")
    combined = pd.concat(batches, ignore_index=True)
    combined = combined.drop_duplicates(subset=["symbol", "timeframe", "open_time", "source"], keep="last")
    return combined.sort_values("open_time").reset_index(drop=True)


def default_output_path(symbol: str, timeframe: str, output_dir: str) -> Path:
    return Path(output_dir) / f"{symbol}_{timeframe}.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch Bybit V5 public klines")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--timeframes", nargs="+", default=["4h"])
    parser.add_argument("--start", default="2019-12-23")
    parser.add_argument("--end")
    parser.add_argument("--category", default="linear")
    parser.add_argument("--output-dir", default="data/raw/bybit/klines")
    parser.add_argument("--instruments-output", default="data/raw/bybit/instruments/BTCUSDT_linear.json")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    timeframes = parse_timeframes(args.timeframes)
    client = BybitPublicClient()
    total_rows = 0
    for timeframe in timeframes:
        frame = fetch_bybit_klines_history(
            symbol=args.symbol,
            timeframe=timeframe,
            start=args.start,
            end=args.end,
            category=args.category,
            client=client,
        )
        path = default_output_path(args.symbol, timeframe, args.output_dir)
        save_bybit_klines(frame, path)
        print(f"Saved {len(frame)} rows to {path}")
        total_rows += len(frame)

    instruments = client.get_instruments_info(category=args.category, symbol=args.symbol)
    instrument_path = Path(args.instruments_output)
    instrument_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(instruments).to_json(instrument_path, orient="records", indent=2)
    print(f"Saved {len(instruments)} instrument rows to {instrument_path}")
    print(f"Completed Bybit kline fetch, total rows: {total_rows}")


if __name__ == "__main__":
    main()
