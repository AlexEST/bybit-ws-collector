from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.data.bybit.bybit_client import BybitPublicClient
from src.data.bybit.bybit_storage import normalize_bybit_funding_rows, parse_timestamp, save_bybit_funding


def fetch_bybit_funding_history(
    *,
    symbol: str,
    start: str | None,
    end: str | None,
    category: str = "linear",
    client: BybitPublicClient | None = None,
) -> pd.DataFrame:
    client = client or BybitPublicClient()
    start_ms = parse_timestamp(start)
    end_ms = parse_timestamp(end) or int(pd.Timestamp.now(tz="UTC").timestamp() * 1000)
    cursor_end = end_ms
    prev_oldest: int | None = None
    batches: list[pd.DataFrame] = []

    while True:
        rows = client.get_funding_rates(
            category=category,
            symbol=symbol,
            end_time=cursor_end,
            start_time=None,
            limit=200,
        )
        if not rows:
            break
        frame = normalize_bybit_funding_rows(rows, symbol=symbol)
        batches.append(frame)
        oldest_ms = int(frame["funding_time"].iloc[0].timestamp() * 1000)
        if start_ms is not None and oldest_ms <= start_ms:
            break
        if len(rows) < 200:
            break
        if prev_oldest is not None and oldest_ms >= prev_oldest:
            break
        prev_oldest = oldest_ms
        cursor_end = oldest_ms - 1
        if start_ms is not None and cursor_end < start_ms:
            break
        client.polite_sleep()

    if not batches:
        return normalize_bybit_funding_rows([], symbol=symbol)
    combined = pd.concat(batches, ignore_index=True)
    combined = combined.drop_duplicates(subset=["symbol", "funding_time"], keep="last")
    combined = combined.sort_values("funding_time").reset_index(drop=True)
    if start_ms is not None:
        combined = combined[combined["funding_time"] >= pd.to_datetime(start_ms, unit="ms", utc=True)]
    if end is not None:
        end_ts = pd.Timestamp(end, tz="UTC")
        combined = combined[combined["funding_time"] <= end_ts]
    return combined.reset_index(drop=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch Bybit V5 public funding history")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--start", default="2019-12-23")
    parser.add_argument("--end")
    parser.add_argument("--category", default="linear")
    parser.add_argument("--output", default=None, help="Output CSV path. Defaults to data/raw/bybit/funding/<symbol>_funding.csv")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    frame = fetch_bybit_funding_history(
        symbol=args.symbol,
        start=args.start,
        end=args.end,
        category=args.category,
    )
    path = Path(args.output) if args.output else Path(f"data/raw/bybit/funding/{args.symbol}_funding.csv")
    save_bybit_funding(frame, path)
    print(f"Saved {len(frame)} rows to {path}")


if __name__ == "__main__":
    main()
