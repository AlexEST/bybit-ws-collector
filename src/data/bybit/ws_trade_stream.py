"""Bybit V5 publicTrade WebSocket collector.

Streams `publicTrade.<symbol>` from Bybit linear-perp public WS, buffers trades
in memory, flushes day-by-day Parquet files and an append-only heartbeat CSV.
Reconnects with exponential backoff. Designed for 24/7 collection on a tiny VPS
or local box.

Storage layout (default):
    data/live/bybit_trades/<YYYY-MM-DD>.parquet  -- one file per UTC day
    data/live/bybit_trades/_heartbeats.csv       -- append-only event log

Trade columns (UTC throughout):
    trade_id         string  Bybit trade id (`i`)
    ts_ms            int64   exchange trade timestamp in ms (`T`)
    ts_utc           datetime64[ns, UTC]  derived from ts_ms
    symbol           string
    taker_side       string  "Buy" | "Sell" — the aggressor side per Bybit V5
    price            float64
    qty              float64
    tick_direction   string
    is_block_trade   bool

Heartbeat columns:
    ts_utc, event_type, last_trade_ts_utc, message
    event_type ∈ {connected, subscribed, ping_sent, message_received,
                   reconnect_scheduled, disconnected, flushed_day, heartbeat}
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import logging
import os
import signal
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

try:
    import websockets
except ImportError as exc:  # pragma: no cover
    raise ImportError("websockets >= 12 is required (`pip install -r requirements.txt`)") from exc


BYBIT_LINEAR_PUBLIC_WS = "wss://stream.bybit.com/v5/public/linear"

TRADE_COLUMNS = [
    "trade_id",
    "ts_ms",
    "ts_utc",
    "symbol",
    "taker_side",
    "price",
    "qty",
    "tick_direction",
    "is_block_trade",
]

HEARTBEAT_COLUMNS = [
    "ts_utc",
    "event_type",
    "last_trade_ts_utc",
    "message",
]


logger = logging.getLogger("bybit_ws_trade_stream")


@dataclass
class CollectorConfig:
    symbol: str = "BTCUSDT"
    output_root: Path = Path("data/live/bybit_trades")
    flush_interval_seconds: float = 600.0
    heartbeat_interval_seconds: float = 30.0
    ws_url: str = BYBIT_LINEAR_PUBLIC_WS
    ping_interval_seconds: float = 20.0
    ping_timeout_seconds: float = 10.0
    reconnect_base_seconds: float = 1.0
    reconnect_max_seconds: float = 60.0
    max_buffer_rows: int = 200_000


@dataclass
class StreamState:
    last_trade_ts_ms: int | None = None
    trade_buffer: list[dict[str, Any]] = field(default_factory=list)
    flushed_days: set[str] = field(default_factory=set)
    stop_event: asyncio.Event = field(default_factory=asyncio.Event)
    last_message_ts: datetime | None = None


def _parse_trade_row(item: dict[str, Any]) -> dict[str, Any]:
    ts_ms = int(item["T"])
    return {
        "trade_id": str(item.get("i", "")),
        "ts_ms": ts_ms,
        "ts_utc": pd.Timestamp(ts_ms, unit="ms", tz="UTC"),
        "symbol": str(item.get("s", "")),
        "taker_side": str(item.get("S", "")),
        "price": float(item["p"]),
        "qty": float(item["v"]),
        "tick_direction": str(item.get("L", "")),
        "is_block_trade": bool(item.get("BT", False)),
    }


def _utc_day_key(ts_ms: int) -> str:
    return pd.Timestamp(ts_ms, unit="ms", tz="UTC").strftime("%Y-%m-%d")


def _heartbeat_path(output_root: Path) -> Path:
    return output_root / "_heartbeats.csv"


def _trades_path(output_root: Path, day_key: str) -> Path:
    return output_root / f"{day_key}.parquet"


def _ensure_dirs(output_root: Path) -> None:
    output_root.mkdir(parents=True, exist_ok=True)


def _write_heartbeat(
    output_root: Path,
    *,
    event_type: str,
    last_trade_ts_ms: int | None,
    message: str = "",
) -> None:
    path = _heartbeat_path(output_root)
    file_exists = path.exists()
    last_trade_ts_iso = (
        pd.Timestamp(last_trade_ts_ms, unit="ms", tz="UTC").isoformat()
        if last_trade_ts_ms is not None
        else ""
    )
    row = {
        "ts_utc": datetime.now(UTC).isoformat(),
        "event_type": event_type,
        "last_trade_ts_utc": last_trade_ts_iso,
        "message": message,
    }
    with path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEARTBEAT_COLUMNS)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def _flush_buffer(output_root: Path, state: StreamState) -> dict[str, int]:
    """Flush in-memory trade buffer to per-day Parquet files.

    Append-by-day strategy: read existing day file (if any), concatenate,
    de-duplicate on trade_id, write back. This keeps day files self-contained
    and idempotent across collector restarts.
    """
    if not state.trade_buffer:
        return {}
    by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in state.trade_buffer:
        by_day[_utc_day_key(int(row["ts_ms"]))].append(row)
    written: dict[str, int] = {}
    for day_key, rows in by_day.items():
        path = _trades_path(output_root, day_key)
        new_frame = pd.DataFrame(rows, columns=TRADE_COLUMNS)
        if path.exists():
            try:
                existing = pd.read_parquet(path)
                combined = pd.concat([existing, new_frame], ignore_index=True)
            except Exception as exc:  # pragma: no cover
                logger.warning("Failed to read existing parquet %s: %s — overwriting", path, exc)
                combined = new_frame
        else:
            combined = new_frame
        combined = combined.drop_duplicates(subset=["trade_id"], keep="last")
        combined = combined.sort_values("ts_ms").reset_index(drop=True)
        combined.to_parquet(path, index=False)
        written[day_key] = len(rows)
        state.flushed_days.add(day_key)
    state.trade_buffer.clear()
    _write_heartbeat(
        output_root,
        event_type="flushed_day",
        last_trade_ts_ms=state.last_trade_ts_ms,
        message=json.dumps(written),
    )
    logger.info("Flushed buffer: %s", written)
    return written


async def _flush_loop(config: CollectorConfig, state: StreamState) -> None:
    while not state.stop_event.is_set():
        try:
            await asyncio.wait_for(state.stop_event.wait(), timeout=config.flush_interval_seconds)
        except asyncio.TimeoutError:
            pass
        try:
            _flush_buffer(config.output_root, state)
        except Exception as exc:  # pragma: no cover
            logger.exception("Flush failed: %s", exc)


async def _heartbeat_loop(config: CollectorConfig, state: StreamState) -> None:
    while not state.stop_event.is_set():
        try:
            await asyncio.wait_for(state.stop_event.wait(), timeout=config.heartbeat_interval_seconds)
        except asyncio.TimeoutError:
            pass
        message = ""
        if state.last_message_ts is not None:
            seconds_since = (datetime.now(UTC) - state.last_message_ts).total_seconds()
            message = f"buffer_rows={len(state.trade_buffer)};secs_since_last_msg={seconds_since:.1f}"
        _write_heartbeat(
            config.output_root,
            event_type="heartbeat",
            last_trade_ts_ms=state.last_trade_ts_ms,
            message=message,
        )


async def _stream_loop(config: CollectorConfig, state: StreamState) -> None:
    backoff = config.reconnect_base_seconds
    while not state.stop_event.is_set():
        try:
            async with websockets.connect(
                config.ws_url,
                ping_interval=config.ping_interval_seconds,
                ping_timeout=config.ping_timeout_seconds,
                max_queue=4096,
            ) as ws:
                _write_heartbeat(
                    config.output_root,
                    event_type="connected",
                    last_trade_ts_ms=state.last_trade_ts_ms,
                    message=config.ws_url,
                )
                logger.info("Connected to %s", config.ws_url)
                topic = f"publicTrade.{config.symbol}"
                await ws.send(json.dumps({"op": "subscribe", "args": [topic]}))
                _write_heartbeat(
                    config.output_root,
                    event_type="subscribed",
                    last_trade_ts_ms=state.last_trade_ts_ms,
                    message=topic,
                )
                backoff = config.reconnect_base_seconds
                async for raw_message in ws:
                    if state.stop_event.is_set():
                        break
                    state.last_message_ts = datetime.now(UTC)
                    try:
                        payload = json.loads(raw_message)
                    except json.JSONDecodeError:
                        logger.warning("Non-JSON message ignored")
                        continue
                    if payload.get("topic") != topic:
                        continue
                    items = payload.get("data") or []
                    for item in items:
                        try:
                            row = _parse_trade_row(item)
                        except (KeyError, ValueError) as exc:
                            logger.warning("Bad trade row skipped: %s — %s", exc, item)
                            continue
                        state.trade_buffer.append(row)
                        state.last_trade_ts_ms = row["ts_ms"]
                    if len(state.trade_buffer) >= config.max_buffer_rows:
                        _flush_buffer(config.output_root, state)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning("WS error: %s — reconnecting in %.1fs", exc, backoff)
            _write_heartbeat(
                config.output_root,
                event_type="disconnected",
                last_trade_ts_ms=state.last_trade_ts_ms,
                message=str(exc),
            )
            try:
                await asyncio.wait_for(state.stop_event.wait(), timeout=backoff)
            except asyncio.TimeoutError:
                pass
            backoff = min(backoff * 2.0, config.reconnect_max_seconds)
            _write_heartbeat(
                config.output_root,
                event_type="reconnect_scheduled",
                last_trade_ts_ms=state.last_trade_ts_ms,
                message=f"backoff_seconds={backoff:.1f}",
            )


def _install_signal_handlers(state: StreamState) -> None:
    def _handler(signum, _frame):  # pragma: no cover
        logger.info("Received signal %s — shutting down", signum)
        state.stop_event.set()

    if sys.platform != "win32":
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, _handler)
    else:
        signal.signal(signal.SIGINT, _handler)


async def run_collector(config: CollectorConfig, *, run_seconds: float | None = None) -> StreamState:
    _ensure_dirs(config.output_root)
    state = StreamState()
    _install_signal_handlers(state)
    tasks = [
        asyncio.create_task(_stream_loop(config, state), name="stream"),
        asyncio.create_task(_flush_loop(config, state), name="flush"),
        asyncio.create_task(_heartbeat_loop(config, state), name="heartbeat"),
    ]
    if run_seconds is not None:
        async def _stopper() -> None:
            await asyncio.sleep(run_seconds)
            state.stop_event.set()
        tasks.append(asyncio.create_task(_stopper(), name="stopper"))
    try:
        await state.stop_event.wait()
    finally:
        for task in tasks:
            if not task.done():
                task.cancel()
        for task in tasks:
            try:
                await task
            except (asyncio.CancelledError, Exception):  # pragma: no cover
                pass
        _flush_buffer(config.output_root, state)
    return state


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bybit V5 publicTrade collector → daily Parquet")
    parser.add_argument("--symbol", default=os.getenv("SYMBOL", "BTCUSDT"))
    parser.add_argument("--output-root", default=os.getenv("OUTPUT_ROOT", "data/live/bybit_trades"))
    parser.add_argument(
        "--flush-interval-seconds",
        type=float,
        default=float(os.getenv("FLUSH_INTERVAL_SECONDS", "600")),
    )
    parser.add_argument(
        "--heartbeat-interval-seconds",
        type=float,
        default=float(os.getenv("HEARTBEAT_INTERVAL_SECONDS", "30")),
    )
    parser.add_argument(
        "--max-buffer-rows",
        type=int,
        default=int(os.getenv("MAX_BUFFER_ROWS", "200000")),
    )
    parser.add_argument("--run-seconds", type=float, default=None, help="Optional auto-stop for smoke runs")
    parser.add_argument("--log-level", default=os.getenv("LOG_LEVEL", "INFO"))
    return parser


def main() -> None:
    args = build_parser().parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )
    config = CollectorConfig(
        symbol=args.symbol,
        output_root=Path(args.output_root),
        flush_interval_seconds=args.flush_interval_seconds,
        heartbeat_interval_seconds=args.heartbeat_interval_seconds,
        max_buffer_rows=args.max_buffer_rows,
    )
    asyncio.run(run_collector(config, run_seconds=args.run_seconds))


if __name__ == "__main__":
    main()
