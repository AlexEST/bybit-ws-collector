"""CVD-divergence base-rate test against price swings.

Methodology (small, intentional scope):
  1. Resample raw publicTrade rows to 1-minute bars: open/close price + buy_qty + sell_qty.
  2. Compute Cumulative Volume Delta (CVD) = cumsum(buy_qty - sell_qty), reset at UTC midnight.
  3. Detect swing highs/lows via ZigZag with min reversal threshold (default 1.5%).
  4. At each swing point, measure slope of price vs slope of CVD over the lookback window
     ending at the swing (default 60 min). Divergence at a swing high is defined as:
       - price slope > 0 (price was rising into the high)
       - CVD slope <= 0 (CVD was flat or falling — buyers losing aggression)
     Symmetric for swing lows.
  5. Compute a control: at N random non-swing minutes with the same lookback, what fraction
     show "divergence" by the same definition? This is the null base rate.
  6. The signal is: P(divergence | swing) - P(divergence | random) = lift.

Limitations:
  - 1-min granularity is coarse for HFT-style flow patterns; refine if signal looks promising.
  - ZigZag is post-hoc — swings only confirmed AFTER the reversal completes.
  - Sample size at single-day granularity is tiny (5-15 swings/day). Real verdict needs >=2 weeks.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd


def compute_minute_bars(trades: pd.DataFrame) -> pd.DataFrame:
    """Aggregate raw publicTrade rows to 1-min bars.

    Output columns: minute_utc, open, close, buy_qty, sell_qty, delta, total_qty.
    """
    if trades.empty:
        return pd.DataFrame(columns=["minute_utc", "open", "close", "buy_qty", "sell_qty", "delta", "total_qty"])
    frame = trades.copy()
    frame["ts_utc"] = pd.to_datetime(frame["ts_utc"], utc=True, format="mixed")
    frame["minute_utc"] = frame["ts_utc"].dt.floor("min")
    frame = frame.sort_values("ts_utc")
    grouped = frame.groupby("minute_utc")
    bars = grouped.agg(
        open=("price", "first"),
        close=("price", "last"),
    ).reset_index()
    side_qty = (
        frame.groupby(["minute_utc", "taker_side"])["qty"].sum().unstack(fill_value=0.0).reset_index()
    )
    if "Buy" not in side_qty.columns:
        side_qty["Buy"] = 0.0
    if "Sell" not in side_qty.columns:
        side_qty["Sell"] = 0.0
    side_qty = side_qty.rename(columns={"Buy": "buy_qty", "Sell": "sell_qty"})
    bars = bars.merge(side_qty[["minute_utc", "buy_qty", "sell_qty"]], on="minute_utc", how="left")
    bars["buy_qty"] = bars["buy_qty"].fillna(0.0)
    bars["sell_qty"] = bars["sell_qty"].fillna(0.0)
    bars["delta"] = bars["buy_qty"] - bars["sell_qty"]
    bars["total_qty"] = bars["buy_qty"] + bars["sell_qty"]
    return bars.sort_values("minute_utc").reset_index(drop=True)


def compute_cvd(minute_bars: pd.DataFrame, reset_daily: bool = True) -> pd.DataFrame:
    """Cumulative Volume Delta. Resets at UTC midnight if reset_daily."""
    if minute_bars.empty:
        out = minute_bars.copy()
        out["cvd"] = pd.Series(dtype=float)
        return out
    out = minute_bars.copy()
    if reset_daily:
        out["day"] = out["minute_utc"].dt.floor("D")
        out["cvd"] = out.groupby("day")["delta"].cumsum()
        out = out.drop(columns=["day"])
    else:
        out["cvd"] = out["delta"].cumsum()
    return out


def detect_swings_zigzag(prices: pd.Series, min_reversal_pct: float = 1.5) -> pd.DataFrame:
    """ZigZag swing detector with proper init.

    Two-pass: (1) determine initial trend direction by finding the first index
    where price has moved >= threshold from the start; (2) walk from index 0
    with that direction set, recording extremes on each reversal.
    """
    if prices.empty:
        return pd.DataFrame(columns=["index_pos", "swing_type", "price"])
    threshold = min_reversal_pct / 100.0
    n = len(prices)
    p0 = float(prices.iloc[0])
    if p0 <= 0.0:
        return pd.DataFrame(columns=["index_pos", "swing_type", "price"])

    # Pass 1: find init direction. First price that has moved >= threshold from p0
    # determines whether the initial leg is an uptrend or downtrend.
    init_direction = 0
    for i in range(1, n):
        change = (float(prices.iloc[i]) - p0) / p0
        if abs(change) >= threshold:
            init_direction = 1 if change > 0 else -1
            break
    if init_direction == 0:
        return pd.DataFrame(columns=["index_pos", "swing_type", "price"])

    # Pass 2: walk with direction set.
    rows: list[dict[str, object]] = []
    direction = init_direction
    extreme_idx = 0
    extreme_price = p0
    for i in range(1, n):
        p = float(prices.iloc[i])
        if direction == 1:
            if p > extreme_price:
                extreme_price = p
                extreme_idx = i
                continue
            drawdown = (extreme_price - p) / extreme_price if extreme_price > 0 else 0.0
            if drawdown >= threshold:
                rows.append({"index_pos": extreme_idx, "swing_type": "high", "price": extreme_price})
                direction = -1
                extreme_idx = i
                extreme_price = p
        else:  # direction == -1
            if p < extreme_price:
                extreme_price = p
                extreme_idx = i
                continue
            rally = (p - extreme_price) / extreme_price if extreme_price > 0 else 0.0
            if rally >= threshold:
                rows.append({"index_pos": extreme_idx, "swing_type": "low", "price": extreme_price})
                direction = 1
                extreme_idx = i
                extreme_price = p
    return pd.DataFrame(rows)


def _slope(series: pd.Series) -> float:
    """Simple OLS slope (units per index step). Returns 0.0 for trivial series."""
    if len(series) < 2:
        return 0.0
    y = series.to_numpy(dtype=float)
    x = np.arange(len(y), dtype=float)
    if np.allclose(y, y[0]):
        return 0.0
    cov = np.cov(x, y, ddof=0)
    if cov[0, 0] == 0.0:
        return 0.0
    return float(cov[0, 1] / cov[0, 0])


@dataclass(frozen=True)
class DivergenceWindow:
    end_idx: int
    swing_type: str
    price_slope: float
    cvd_slope: float
    divergence: bool
    note: str = ""


def divergence_at(
    minute_bars_with_cvd: pd.DataFrame,
    end_idx: int,
    swing_type: str,
    lookback_bars: int = 60,
) -> DivergenceWindow:
    """Compute price/CVD slope over [end_idx - lookback, end_idx], decide divergence.

    For swing_type='high': divergence = price_slope > 0 and cvd_slope <= 0.
    For swing_type='low': divergence = price_slope < 0 and cvd_slope >= 0.
    """
    if end_idx < 0 or end_idx >= len(minute_bars_with_cvd):
        return DivergenceWindow(end_idx, swing_type, 0.0, 0.0, False, "out_of_range")
    start_idx = max(0, end_idx - lookback_bars + 1)
    window = minute_bars_with_cvd.iloc[start_idx : end_idx + 1]
    if len(window) < max(10, lookback_bars // 2):
        return DivergenceWindow(end_idx, swing_type, 0.0, 0.0, False, "insufficient_window")
    price_slope = _slope(window["close"])
    cvd_slope = _slope(window["cvd"])
    if swing_type == "high":
        is_divergence = price_slope > 0.0 and cvd_slope <= 0.0
    elif swing_type == "low":
        is_divergence = price_slope < 0.0 and cvd_slope >= 0.0
    else:
        return DivergenceWindow(end_idx, swing_type, price_slope, cvd_slope, False, "unknown_swing_type")
    return DivergenceWindow(end_idx, swing_type, price_slope, cvd_slope, bool(is_divergence))


def evaluate_swing_divergences(
    minute_bars_with_cvd: pd.DataFrame,
    swings: pd.DataFrame,
    lookback_bars: int = 60,
) -> pd.DataFrame:
    if swings.empty:
        return pd.DataFrame(
            columns=["minute_utc", "swing_type", "price", "price_slope", "cvd_slope", "divergence", "note"]
        )
    rows: list[dict[str, object]] = []
    for _, swing in swings.iterrows():
        window = divergence_at(
            minute_bars_with_cvd,
            int(swing["index_pos"]),
            str(swing["swing_type"]),
            lookback_bars=lookback_bars,
        )
        ts = minute_bars_with_cvd["minute_utc"].iloc[int(swing["index_pos"])]
        rows.append(
            {
                "minute_utc": ts,
                "swing_type": swing["swing_type"],
                "price": float(swing["price"]),
                "price_slope": window.price_slope,
                "cvd_slope": window.cvd_slope,
                "divergence": window.divergence,
                "note": window.note,
            }
        )
    return pd.DataFrame(rows)


def evaluate_random_baseline(
    minute_bars_with_cvd: pd.DataFrame,
    swing_indices: Iterable[int],
    n_samples: int = 200,
    lookback_bars: int = 60,
    seed: int = 42,
    exclusion_radius_bars: int = 30,
) -> pd.DataFrame:
    """Sample non-swing minutes; at each, compute "divergence" by both swing-type rules.

    For a fair null, we ask: at a random minute (not within `exclusion_radius_bars`
    of any detected swing), what fraction would be flagged as divergence under EITHER
    swing-type rule? The non-swing minute doesn't have a known reversal direction,
    so we test for any divergence.
    """
    if minute_bars_with_cvd.empty:
        return pd.DataFrame()
    excluded = set()
    for s_idx in swing_indices:
        for offset in range(-exclusion_radius_bars, exclusion_radius_bars + 1):
            excluded.add(int(s_idx) + offset)
    valid_indices = [i for i in range(lookback_bars, len(minute_bars_with_cvd)) if i not in excluded]
    if not valid_indices:
        return pd.DataFrame()
    rng = np.random.default_rng(seed)
    chosen = rng.choice(valid_indices, size=min(n_samples, len(valid_indices)), replace=False)
    rows: list[dict[str, object]] = []
    for idx in chosen:
        idx_int = int(idx)
        high_div = divergence_at(minute_bars_with_cvd, idx_int, "high", lookback_bars=lookback_bars)
        low_div = divergence_at(minute_bars_with_cvd, idx_int, "low", lookback_bars=lookback_bars)
        any_divergence = bool(high_div.divergence or low_div.divergence)
        rows.append(
            {
                "minute_utc": minute_bars_with_cvd["minute_utc"].iloc[idx_int],
                "price_slope": high_div.price_slope,
                "cvd_slope": high_div.cvd_slope,
                "any_divergence": any_divergence,
            }
        )
    return pd.DataFrame(rows)


def base_rate_summary(
    swing_divergences: pd.DataFrame,
    random_baseline: pd.DataFrame,
) -> dict[str, float]:
    n_swings = int(len(swing_divergences))
    n_swing_div = int(swing_divergences["divergence"].sum()) if "divergence" in swing_divergences.columns and n_swings > 0 else 0
    n_random = int(len(random_baseline))
    n_random_div = int(random_baseline["any_divergence"].sum()) if "any_divergence" in random_baseline.columns and n_random > 0 else 0
    swing_rate = n_swing_div / n_swings if n_swings > 0 else 0.0
    random_rate = n_random_div / n_random if n_random > 0 else 0.0
    lift = swing_rate - random_rate
    return {
        "n_swings": n_swings,
        "n_swing_divergences": n_swing_div,
        "swing_divergence_rate": swing_rate,
        "n_random_samples": n_random,
        "n_random_divergences": n_random_div,
        "random_divergence_rate": random_rate,
        "lift": lift,
    }
