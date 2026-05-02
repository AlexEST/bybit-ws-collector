from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any

import pandas as pd

from src.research_intraday.intraday_storage import (
    detect_missing_candles,
    normalize_ohlcv_rows,
    output_path,
    parse_timeframes,
    read_coverage,
    save_ohlcv,
    timeframe_to_delta,
)


def _resolve_symbol(markets: dict[str, dict[str, Any]], requested_symbol: str) -> str:
    if requested_symbol in markets:
        return requested_symbol
    candidates = [requested_symbol, "BTC/USDT:USDT", "BTCUSDT", "BTC/USDT"]
    for candidate in candidates:
        if candidate in markets:
            return candidate
    for market_symbol, market in markets.items():
        if not isinstance(market, dict):
            continue
        if market.get("base") == "BTC" and market.get("quote") == "USDT" and market.get("swap"):
            return market_symbol
    raise ValueError(f"Could not resolve Bybit symbol for request: {requested_symbol}")


def _create_exchange() -> Any:
    try:
        import ccxt  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("ccxt is required for this downloader. Install with: pip install ccxt") from exc
    exchange = ccxt.bybit(
        {
            "enableRateLimit": True,
            "options": {"defaultType": "swap"},
            "timeout": 30000,
        }
    )
    return exchange


def fetch_ohlcv_range(
    *,
    exchange: Any,
    ccxt_symbol: str,
    timeframe: str,
    start: pd.Timestamp,
    end: pd.Timestamp,
    max_retries: int = 5,
) -> pd.DataFrame:
    since_ms = int(start.timestamp() * 1000)
    end_ms = int(end.timestamp() * 1000)
    all_rows: list[list[float | int]] = []
    last_ts: int | None = None
    timeframe_delta_ms = int(timeframe_to_delta(timeframe).total_seconds() * 1000)

    while since_ms <= end_ms:
        rows: list[list[float | int]] | None = None
        for attempt in range(max_retries):
            try:
                rows = exchange.fetch_ohlcv(ccxt_symbol, timeframe=timeframe, since=since_ms, limit=1000)
                break
            except Exception:  # noqa: BLE001
                if attempt == max_retries - 1:
                    raise
                time.sleep(0.5 * (attempt + 1))
        if not rows:
            break
        filtered = [row for row in rows if int(row[0]) <= end_ms]
        if not filtered:
            break
        all_rows.extend(filtered)
        current_last_ts = int(filtered[-1][0])
        if last_ts is not None and current_last_ts <= last_ts:
            break
        last_ts = current_last_ts
        since_ms = current_last_ts + timeframe_delta_ms
        if len(rows) < 1000:
            break
        time.sleep(0.05)

    frame = normalize_ohlcv_rows(
        all_rows,
        symbol=ccxt_symbol,
        timeframe=timeframe,
        exchange="bybit",
        source="ccxt",
    )
    return frame


def _download_timeframe(
    *,
    exchange: Any,
    ccxt_symbol: str,
    timeframe: str,
    start: pd.Timestamp,
    end: pd.Timestamp,
    data_root: Path,
) -> tuple[Path, int, pd.DataFrame]:
    path = output_path(data_root, ccxt_symbol, timeframe)
    existing_start, existing_end = read_coverage(path)

    chunks: list[pd.DataFrame] = []
    if existing_start is None or existing_end is None:
        chunks.append(
            fetch_ohlcv_range(
                exchange=exchange,
                ccxt_symbol=ccxt_symbol,
                timeframe=timeframe,
                start=start,
                end=end,
            )
        )
    else:
        if start < existing_start:
            chunks.append(
                fetch_ohlcv_range(
                    exchange=exchange,
                    ccxt_symbol=ccxt_symbol,
                    timeframe=timeframe,
                    start=start,
                    end=min(existing_start - timeframe_to_delta(timeframe), end),
                )
            )
        if end > existing_end:
            chunks.append(
                fetch_ohlcv_range(
                    exchange=exchange,
                    ccxt_symbol=ccxt_symbol,
                    timeframe=timeframe,
                    start=max(existing_end + timeframe_to_delta(timeframe), start),
                    end=end,
                )
            )

    if chunks:
        merged = pd.concat(chunks, ignore_index=True) if len(chunks) > 1 else chunks[0]
        saved = save_ohlcv(merged, path)
    else:
        saved = pd.read_csv(path)
        saved["timestamp"] = pd.to_datetime(saved["timestamp"], utc=True, format="mixed")
    missing = detect_missing_candles(saved, timeframe)
    return path, int(len(saved)), missing


def run_downloader(
    *,
    symbol: str,
    timeframes: list[str],
    start: str,
    end: str,
    data_root: str = "data/raw/bybit_ccxt",
) -> dict[str, Any]:
    exchange = _create_exchange()
    markets = exchange.load_markets()
    resolved_symbol = _resolve_symbol(markets, symbol)
    start_ts = pd.Timestamp(start, tz="UTC")
    end_ts = pd.Timestamp(end, tz="UTC")
    root = Path(data_root)
    root.mkdir(parents=True, exist_ok=True)

    summary: dict[str, Any] = {"requested_symbol": symbol, "resolved_symbol": resolved_symbol, "timeframes": {}}
    for timeframe in timeframes:
        path, rows, missing = _download_timeframe(
            exchange=exchange,
            ccxt_symbol=resolved_symbol,
            timeframe=timeframe,
            start=start_ts,
            end=end_ts,
            data_root=root,
        )
        summary["timeframes"][timeframe] = {
            "path": str(path),
            "rows": rows,
            "missing_candles": int(len(missing)),
        }
        print(f"[{timeframe}] saved rows={rows} path={path} missing={len(missing)}")
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Download Bybit OHLCV via CCXT for intraday research")
    parser.add_argument("--symbol", default="BTC/USDT:USDT")
    parser.add_argument("--timeframes", nargs="+", default=["5m", "15m", "1h", "4h", "1d"])
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--data-root", default="data/raw/bybit_ccxt")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    timeframes = parse_timeframes(args.timeframes)
    summary = run_downloader(
        symbol=args.symbol,
        timeframes=timeframes,
        start=args.start,
        end=args.end,
        data_root=args.data_root,
    )
    print(f"Resolved CCXT symbol: {summary['resolved_symbol']}")


if __name__ == "__main__":
    main()
