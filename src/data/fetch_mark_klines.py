from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.data.binance_client import BinanceFuturesClient
from src.data.fetch_klines import INTERVAL_TO_MS
from src.data.storage import append_and_deduplicate


MARK_KLINE_COLUMNS = [
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "close_time",
]


def parse_timestamp(value: str | None) -> int | None:
    if not value:
        return None
    return int(pd.Timestamp(value, tz="UTC").timestamp() * 1000)


def parse_timeframes(raw: list[str]) -> list[str]:
    merged = ",".join(raw)
    values = [item.strip() for item in merged.split(",") if item.strip()]
    if not values:
        raise ValueError("At least one timeframe must be provided")
    unsupported = [value for value in values if value not in INTERVAL_TO_MS]
    if unsupported:
        raise ValueError(f"Unsupported timeframe(s): {unsupported}")
    return values


def mark_klines_to_frame(rows: list[list[object]], symbol: str, timeframe: str) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=["symbol", "timeframe", "source", *MARK_KLINE_COLUMNS])
    frame = pd.DataFrame(rows)
    frame = frame.iloc[:, :6]
    frame.columns = MARK_KLINE_COLUMNS
    frame["open_time"] = pd.to_numeric(frame["open_time"], errors="coerce")
    frame["close_time"] = pd.to_numeric(frame["close_time"], errors="coerce")
    frame["open_time"] = pd.to_datetime(frame["open_time"], unit="ms", utc=True)
    frame["close_time"] = pd.to_datetime(frame["close_time"], unit="ms", utc=True)
    for column in ("open", "high", "low", "close"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame.insert(0, "source", "mark")
    frame.insert(0, "timeframe", timeframe)
    frame.insert(0, "symbol", symbol)
    return frame


def fetch_mark_klines_history(
    *,
    symbol: str,
    timeframe: str,
    start: str | None,
    end: str | None,
    client: BinanceFuturesClient | None = None,
) -> pd.DataFrame:
    client = client or BinanceFuturesClient()
    interval_ms = INTERVAL_TO_MS[timeframe]
    start_ms = parse_timestamp(start)
    end_ms = parse_timestamp(end)
    next_start = start_ms
    batches: list[pd.DataFrame] = []

    while True:
        batch = client.get_mark_price_klines(
            symbol=symbol,
            interval=timeframe,
            start_time=next_start,
            end_time=end_ms,
            limit=1500,
        )
        if not batch:
            break
        frame = mark_klines_to_frame(batch, symbol=symbol, timeframe=timeframe)
        batches.append(frame)

        last_open_time = int(frame["open_time"].iloc[-1].timestamp() * 1000)
        if len(frame) < 1500 and (end_ms is None or last_open_time + interval_ms > end_ms):
            break
        next_start = last_open_time + interval_ms
        if end_ms is not None and next_start > end_ms:
            break
        client.polite_sleep()

    if not batches:
        return pd.DataFrame(columns=["symbol", "timeframe", "source", *MARK_KLINE_COLUMNS])
    combined = pd.concat(batches, ignore_index=True)
    combined = combined.drop_duplicates(subset=["symbol", "timeframe", "open_time"], keep="last")
    return combined.sort_values("open_time").reset_index(drop=True)


def default_output_path(symbol: str, timeframe: str, output_dir: str) -> Path:
    return Path(output_dir) / f"{symbol}_{timeframe}.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch Binance USD-M Futures mark-price klines")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--timeframes", nargs="+", default=["4h"])
    parser.add_argument("--start", default="2019-09-01")
    parser.add_argument("--end")
    parser.add_argument("--output-dir", default="data/raw/mark_klines")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    timeframes = parse_timeframes(args.timeframes)
    client = BinanceFuturesClient()
    total_rows = 0
    for timeframe in timeframes:
        frame = fetch_mark_klines_history(
            symbol=args.symbol,
            timeframe=timeframe,
            start=args.start,
            end=args.end,
            client=client,
        )
        output_path = default_output_path(args.symbol, timeframe, args.output_dir)
        append_and_deduplicate(
            df=frame,
            path=output_path,
            subset=["symbol", "timeframe", "open_time"],
            sort_by=["open_time"],
        )
        total_rows += len(frame)
        print(f"Saved {len(frame)} rows to {output_path}")
    print(f"Completed mark-price download for {len(timeframes)} timeframe(s), total fetched rows: {total_rows}")


if __name__ == "__main__":
    main()
