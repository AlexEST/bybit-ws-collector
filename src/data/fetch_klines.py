from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.data.binance_client import BinanceFuturesClient
from src.data.storage import RAW_KLINE_COLUMNS, append_and_deduplicate, save_json


INTERVAL_TO_MS = {
    "1m": 60_000,
    "3m": 180_000,
    "5m": 300_000,
    "15m": 900_000,
    "30m": 1_800_000,
    "1h": 3_600_000,
    "2h": 7_200_000,
    "4h": 14_400_000,
    "6h": 21_600_000,
    "8h": 28_800_000,
    "12h": 43_200_000,
    "1d": 86_400_000,
}


def parse_timestamp(value: str | None) -> int | None:
    if not value:
        return None
    return int(pd.Timestamp(value, tz="UTC").timestamp() * 1000)


def klines_to_frame(rows: list[list[object]], symbol: str, interval: str) -> pd.DataFrame:
    df = pd.DataFrame(rows, columns=RAW_KLINE_COLUMNS)
    df = df.drop(columns=["ignore"])
    df.insert(0, "interval", interval)
    df.insert(0, "symbol", symbol)
    df["open_time"] = pd.to_datetime(df["open_time"], unit="ms", utc=True)
    df["close_time"] = pd.to_datetime(df["close_time"], unit="ms", utc=True)
    numeric_columns = [column for column in df.columns if column not in {"symbol", "interval", "open_time", "close_time"}]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    return df


def fetch_klines_history(
    symbol: str,
    interval: str,
    start: str | None,
    end: str | None,
    client: BinanceFuturesClient | None = None,
) -> pd.DataFrame:
    if interval not in INTERVAL_TO_MS:
        raise ValueError(f"Unsupported interval: {interval}")

    client = client or BinanceFuturesClient()
    interval_ms = INTERVAL_TO_MS[interval]
    start_ms = parse_timestamp(start)
    end_ms = parse_timestamp(end)
    next_start = start_ms
    batches: list[pd.DataFrame] = []

    while True:
        batch = client.get_klines(
            symbol=symbol,
            interval=interval,
            start_time=next_start,
            end_time=end_ms,
            limit=1500,
        )
        if not batch:
            break

        frame = klines_to_frame(batch, symbol=symbol, interval=interval)
        batches.append(frame)

        last_open_time = int(frame["open_time"].iloc[-1].timestamp() * 1000)
        if len(frame) < 1500 and (end_ms is None or last_open_time + interval_ms > end_ms):
            break

        next_start = last_open_time + interval_ms
        if end_ms is not None and next_start > end_ms:
            break
        client.polite_sleep()

    if not batches:
        return pd.DataFrame(columns=["symbol", "interval", *RAW_KLINE_COLUMNS[:-1]])

    combined = pd.concat(batches, ignore_index=True)
    combined = combined.drop_duplicates(subset=["symbol", "interval", "open_time"], keep="last")
    return combined.sort_values("open_time").reset_index(drop=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch Binance USD-M Futures klines")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--interval", default="4h")
    parser.add_argument("--start", default="2019-09-01")
    parser.add_argument("--end")
    parser.add_argument("--output", default="data/raw/klines/BTCUSDT_4h.csv")
    parser.add_argument("--meta-output", default="data/raw/klines/BTCUSDT_exchange_info.json")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    client = BinanceFuturesClient()
    df = fetch_klines_history(
        symbol=args.symbol,
        interval=args.interval,
        start=args.start,
        end=args.end,
        client=client,
    )
    output_path = Path(args.output)
    append_and_deduplicate(
        df=df,
        path=output_path,
        subset=["symbol", "interval", "open_time"],
        sort_by=["open_time"],
    )

    metadata = client.get_symbol_metadata(args.symbol)
    save_json(
        {
            "symbol": metadata.symbol,
            "base_asset": metadata.base_asset,
            "quote_asset": metadata.quote_asset,
            "tick_size": metadata.tick_size,
            "step_size": metadata.step_size,
        },
        Path(args.meta_output),
    )
    print(f"Saved {len(df)} rows to {output_path}")


if __name__ == "__main__":
    main()
