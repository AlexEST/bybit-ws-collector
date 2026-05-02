"""Day-1 sanity check for collected Bybit publicTrade Parquet files.

Validates that taker-side semantics agree with price direction on a strong-trend
day. Produces a simple agreement metric and writes a markdown summary.

Why this matters: Bybit V5 `S` field is the *taker* side ("Buy" = market-buy
aggressor). Binance/Bybit/CCXT semantics around `buyer_maker` do NOT all agree.
If our parser is inverted, the net taker delta will move *opposite* to price.
The sanity check is intentionally trivial — sum buy_qty - sum sell_qty for the
day, compare sign to (close - open). If they disagree on a strong-trend day,
fix the parser before computing CVD or anything downstream.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd


def load_day_trades(parquet_path: Path) -> pd.DataFrame:
    if not parquet_path.exists():
        raise FileNotFoundError(f"Trades parquet not found: {parquet_path}")
    return pd.read_parquet(parquet_path)


def load_daily_candle(klines_csv: Path, day: str) -> dict[str, float] | None:
    if not klines_csv.exists():
        return None
    frame = pd.read_csv(klines_csv)
    if frame.empty:
        return None
    timestamp_column = "timestamp" if "timestamp" in frame.columns else "open_time"
    frame[timestamp_column] = pd.to_datetime(frame[timestamp_column], utc=True, format="mixed")
    day_ts = pd.Timestamp(day, tz="UTC").floor("D")
    candle = frame[frame[timestamp_column] == day_ts]
    if candle.empty:
        return None
    row = candle.iloc[0]
    return {
        "open": float(row["open"]),
        "close": float(row["close"]),
        "high": float(row["high"]),
        "low": float(row["low"]),
        "volume": float(row["volume"]),
    }


def compute_taker_delta(trades: pd.DataFrame) -> dict[str, Any]:
    if trades.empty:
        return {
            "buy_qty": 0.0,
            "sell_qty": 0.0,
            "net_taker_delta": 0.0,
            "buy_count": 0,
            "sell_count": 0,
            "total_volume": 0.0,
            "first_trade_ts": None,
            "last_trade_ts": None,
        }
    grouped = trades.groupby("taker_side")["qty"].agg(["sum", "count"])
    buy_qty = float(grouped.loc["Buy", "sum"]) if "Buy" in grouped.index else 0.0
    sell_qty = float(grouped.loc["Sell", "sum"]) if "Sell" in grouped.index else 0.0
    buy_count = int(grouped.loc["Buy", "count"]) if "Buy" in grouped.index else 0
    sell_count = int(grouped.loc["Sell", "count"]) if "Sell" in grouped.index else 0
    return {
        "buy_qty": buy_qty,
        "sell_qty": sell_qty,
        "net_taker_delta": buy_qty - sell_qty,
        "buy_count": buy_count,
        "sell_count": sell_count,
        "total_volume": buy_qty + sell_qty,
        "first_trade_ts": pd.Timestamp(trades["ts_utc"].min()).isoformat(),
        "last_trade_ts": pd.Timestamp(trades["ts_utc"].max()).isoformat(),
    }


def evaluate_agreement(net_delta: float, price_change: float) -> dict[str, Any]:
    if net_delta == 0.0 or price_change == 0.0:
        return {"agreement": "zero", "agreement_score": 0}
    if (net_delta > 0.0) == (price_change > 0.0):
        return {"agreement": "agree", "agreement_score": 1}
    return {"agreement": "disagree", "agreement_score": -1}


def run_sanity_check(
    *,
    trades_path: Path,
    daily_klines_path: Path | None,
    day: str,
) -> dict[str, Any]:
    trades = load_day_trades(trades_path)
    delta = compute_taker_delta(trades)
    candle = None
    if daily_klines_path is not None:
        candle = load_daily_candle(daily_klines_path, day)

    result: dict[str, Any] = {
        "day": day,
        "trades_path": str(trades_path),
        "daily_klines_path": str(daily_klines_path) if daily_klines_path else None,
        **delta,
    }
    if candle is None:
        result["candle_available"] = False
        result["price_change"] = None
        result["agreement"] = "no_candle"
        result["agreement_score"] = None
        return result

    price_change = candle["close"] - candle["open"]
    result["candle_available"] = True
    result["candle_open"] = candle["open"]
    result["candle_close"] = candle["close"]
    result["price_change"] = price_change
    result["price_change_pct"] = price_change / candle["open"] if candle["open"] > 0 else 0.0
    result.update(evaluate_agreement(delta["net_taker_delta"], price_change))
    return result


def write_summary_markdown(result: dict[str, Any], output_path: Path) -> None:
    lines = [
        f"# Bybit Trades Sanity Check — {result['day']}",
        "",
        f"- Trades parquet: `{result['trades_path']}`",
        f"- Buy taker count / qty: `{result['buy_count']}` / `{result['buy_qty']:.4f}`",
        f"- Sell taker count / qty: `{result['sell_count']}` / `{result['sell_qty']:.4f}`",
        f"- Net taker delta (buy - sell qty): `{result['net_taker_delta']:.4f}`",
        f"- Total volume: `{result['total_volume']:.4f}`",
        f"- Trade time coverage: `{result.get('first_trade_ts')}` → `{result.get('last_trade_ts')}`",
        "",
    ]
    if result.get("candle_available"):
        lines.extend(
            [
                f"- Daily candle open/close: `{result['candle_open']:.2f}` / `{result['candle_close']:.2f}`",
                f"- Price change: `{result['price_change']:.2f}` ({result['price_change_pct']*100:.2f}%)",
                f"- Agreement: **`{result['agreement']}`** (score: `{result['agreement_score']}`)",
                "",
            ]
        )
        if result["agreement"] == "disagree":
            lines.append(
                "**Disagreement detected.** Net taker delta and price change have opposite signs. "
                "Inspect taker_side parsing — Bybit V5 `S` field should map directly to taker side. "
                "If your data flips this, you will compute CVD with inverted sign.",
            )
        elif result["agreement"] == "agree":
            lines.append("Sign agreement holds for this day. Parser is consistent with intuition.")
    else:
        lines.append("No daily candle data available for cross-check (missing klines CSV).")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Day-1 sanity check on collected Bybit publicTrade Parquet vs daily klines."
    )
    parser.add_argument("--day", required=True, help="UTC date YYYY-MM-DD matching parquet filename")
    parser.add_argument("--trades-root", default="data/live/bybit_trades")
    parser.add_argument(
        "--daily-klines",
        default="data/raw/bybit/klines/BTCUSDT_1d.csv",
        help="Path to existing daily klines CSV for cross-check (set to '' to skip)",
    )
    parser.add_argument("--output-dir", default=None)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    trades_path = Path(args.trades_root) / f"{args.day}.parquet"
    daily_klines = Path(args.daily_klines) if args.daily_klines else None
    if daily_klines is not None and not str(daily_klines):
        daily_klines = None
    result = run_sanity_check(trades_path=trades_path, daily_klines_path=daily_klines, day=args.day)
    output_dir = Path(args.output_dir) if args.output_dir else Path(args.trades_root) / "_sanity"
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{args.day}_sanity.json"
    md_path = output_dir / f"{args.day}_sanity.md"
    json_path.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    write_summary_markdown(result, md_path)
    print(f"Sanity check written: {md_path}")
    print(f"Agreement: {result.get('agreement')}")


if __name__ == "__main__":
    main()
