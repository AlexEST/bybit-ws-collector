"""24h+ comprehensive probe for the Railway-deployed Bybit collector.

Pipe to remote python via the base64 pattern:

    $b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes((Get-Content scripts/probe_railway.py -Raw)))
    railway ssh "echo $b64 | base64 -d > /tmp/probe.py && python /tmp/probe.py"
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import pandas as pd

TRADES_ROOT = Path("/data/bybit_trades")
HEARTBEAT = TRADES_ROOT / "_heartbeats.csv"


def per_day_stats() -> None:
    files = sorted(TRADES_ROOT.glob("*.parquet"))
    print(f"=== parquet files: {len(files)} ===")
    for path in files:
        df = pd.read_parquet(path).sort_values("ts_utc").reset_index(drop=True)
        sides = df["taker_side"].value_counts().to_dict()
        buy_qty = float(df.loc[df["taker_side"] == "Buy", "qty"].sum())
        sell_qty = float(df.loc[df["taker_side"] == "Sell", "qty"].sum())
        net_delta = buy_qty - sell_qty
        first_price = float(df["price"].iloc[0])
        last_price = float(df["price"].iloc[-1])
        price_change = last_price - first_price
        first_ts = df["ts_utc"].min()
        last_ts = df["ts_utc"].max()
        duration_min = (last_ts - first_ts).total_seconds() / 60.0
        if net_delta == 0 or price_change == 0:
            agreement = "zero"
        else:
            agreement = "agree" if (net_delta > 0) == (price_change > 0) else "disagree"
        size_mb = path.stat().st_size / 1_000_000.0
        print(f"\n  {path.name}  ({size_mb:.2f} MB)")
        print(f"    rows={len(df)} sides={sides}")
        print(f"    duration={duration_min:.1f} min ({first_ts} -> {last_ts})")
        print(f"    avg_trades_per_sec={len(df) / max(duration_min * 60, 1):.2f}")
        print(f"    buy_qty={buy_qty:.3f} sell_qty={sell_qty:.3f} net_delta={net_delta:+.3f} BTC")
        print(f"    total_volume_btc={buy_qty + sell_qty:.3f}")
        print(f"    first_price={first_price:.2f} last_price={last_price:.2f} change={price_change:+.2f} ({price_change / first_price * 100:+.3f}%)")
        print(f"    sign_agreement: {agreement}")


def hourly_breakdown(latest_only: bool = True) -> None:
    files = sorted(TRADES_ROOT.glob("*.parquet"))
    if not files:
        return
    targets = [files[-1]] if latest_only else files
    for path in targets:
        df = pd.read_parquet(path).sort_values("ts_utc")
        if df.empty:
            continue
        df["hour"] = df["ts_utc"].dt.floor("h")
        hourly = df.groupby("hour").apply(
            lambda g: pd.Series({
                "trades": len(g),
                "buy_qty": float(g.loc[g["taker_side"] == "Buy", "qty"].sum()),
                "sell_qty": float(g.loc[g["taker_side"] == "Sell", "qty"].sum()),
                "first_price": float(g["price"].iloc[0]),
                "last_price": float(g["price"].iloc[-1]),
            })
        ).reset_index()
        hourly["net_delta"] = hourly["buy_qty"] - hourly["sell_qty"]
        hourly["price_change"] = hourly["last_price"] - hourly["first_price"]
        hourly["agree"] = (hourly["net_delta"] > 0) == (hourly["price_change"] > 0)
        print(f"\n=== hourly breakdown: {path.name} ===")
        print(f"  hour                       trades  net_delta  price_chg  agree")
        for _, row in hourly.iterrows():
            print(f"  {row['hour']}  {int(row['trades']):>6}  {row['net_delta']:+9.3f}  {row['price_change']:+9.2f}  {row['agree']}")
        agree_rate = float(hourly["agree"].sum()) / len(hourly) if len(hourly) else 0.0
        print(f"  hourly_agreement_rate={agree_rate:.2%} ({int(hourly['agree'].sum())}/{len(hourly)})")


def heartbeat_health() -> None:
    if not HEARTBEAT.exists():
        print("=== no heartbeat file ===")
        return
    df = pd.read_csv(HEARTBEAT)
    df["ts"] = pd.to_datetime(df["ts_utc"])
    counts = Counter(df["event_type"])
    print(f"\n=== heartbeat events ===")
    for event, cnt in sorted(counts.items()):
        print(f"  {event}: {cnt}")
    hb = df[df["event_type"] == "heartbeat"].sort_values("ts").reset_index(drop=True)
    if len(hb) >= 2:
        gaps = hb["ts"].diff().dt.total_seconds().dropna()
        long_gaps = gaps[gaps > 60]
        print(f"  hb_gap_seconds: max={gaps.max():.1f} mean={gaps.mean():.1f} p50={gaps.median():.1f} p95={gaps.quantile(0.95):.1f} p99={gaps.quantile(0.99):.1f}")
        print(f"  gaps_over_60s: {len(long_gaps)} (out of {len(gaps)})")
        if len(long_gaps) > 0:
            print(f"  longest gaps:")
            for ts, gap in zip(hb["ts"].iloc[1:][gaps > 60].head(10).values, long_gaps.head(10).values):
                print(f"    @ {pd.Timestamp(ts)}: {gap:.1f}s")
    if "disconnected" in counts:
        print(f"\n  disconnects:")
        for _, row in df[df["event_type"] == "disconnected"].iterrows():
            print(f"    {row['ts_utc']}  {row['message']}")
    if counts.get("connected", 0) > 1:
        print(f"\n  reconnections:")
        for _, row in df[df["event_type"] == "connected"].iterrows():
            print(f"    {row['ts_utc']}")
    if "flushed_day" in counts:
        flushes = df[df["event_type"] == "flushed_day"].sort_values("ts").reset_index(drop=True)
        flushes["ts"] = pd.to_datetime(flushes["ts_utc"])
        flush_gaps = flushes["ts"].diff().dt.total_seconds().dropna()
        if len(flush_gaps) > 0:
            print(f"\n  flush cadence: count={len(flushes)} mean_gap={flush_gaps.mean():.1f}s max_gap={flush_gaps.max():.1f}s (expected ~600s)")


if __name__ == "__main__":
    per_day_stats()
    hourly_breakdown(latest_only=False)
    heartbeat_health()
