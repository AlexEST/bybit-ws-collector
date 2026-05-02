from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.data.binance_client import BinanceFuturesClient
from src.data.storage import append_and_deduplicate


def parse_timestamp(value: str | None) -> int | None:
    if not value:
        return None
    return int(pd.Timestamp(value, tz="UTC").timestamp() * 1000)


def funding_to_frame(rows: list[dict[str, object]]) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=["symbol", "funding_rate", "funding_time", "mark_price"])

    df = pd.DataFrame(rows)
    df = df.rename(
        columns={
            "fundingRate": "funding_rate",
            "fundingTime": "funding_time",
            "markPrice": "mark_price",
        }
    )
    df["funding_time"] = pd.to_datetime(df["funding_time"], unit="ms", utc=True).dt.floor("s")
    for column in ("funding_rate", "mark_price"):
        df[column] = pd.to_numeric(df[column], errors="coerce")
    return df[["symbol", "funding_rate", "funding_time", "mark_price"]]


def fetch_funding_history(
    symbol: str,
    start: str | None,
    end: str | None,
    client: BinanceFuturesClient | None = None,
) -> pd.DataFrame:
    client = client or BinanceFuturesClient()
    start_ms = parse_timestamp(start)
    end_ms = parse_timestamp(end)
    next_start = start_ms
    batches: list[pd.DataFrame] = []

    while True:
        batch = client.get_funding_rates(
            symbol=symbol,
            start_time=next_start,
            end_time=end_ms,
            limit=1000,
        )
        if not batch:
            break

        frame = funding_to_frame(batch)
        batches.append(frame)

        last_time = int(frame["funding_time"].iloc[-1].timestamp() * 1000)
        if len(frame) < 1000 and (end_ms is None or last_time >= end_ms):
            break

        next_start = last_time + 1
        if end_ms is not None and next_start > end_ms:
            break
        client.polite_sleep()

    if not batches:
        return pd.DataFrame(columns=["symbol", "funding_rate", "funding_time", "mark_price"])

    combined = pd.concat(batches, ignore_index=True)
    combined = combined.drop_duplicates(subset=["symbol", "funding_time"], keep="last")
    return combined.sort_values("funding_time").reset_index(drop=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch Binance USD-M Futures funding history")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--start", default="2019-09-01")
    parser.add_argument("--end")
    parser.add_argument("--output", default="data/raw/funding/BTCUSDT_funding.csv")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    df = fetch_funding_history(symbol=args.symbol, start=args.start, end=args.end)
    output_path = Path(args.output)
    append_and_deduplicate(
        df=df,
        path=output_path,
        subset=["symbol", "funding_time"],
        sort_by=["funding_time"],
    )
    print(f"Saved {len(df)} rows to {output_path}")


if __name__ == "__main__":
    main()
