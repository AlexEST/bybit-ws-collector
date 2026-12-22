"""Independent audit toolkit: a second implementation of the baseline plus the pre-registered candidates.

The Donchian simulator is written from the README spec and shares no code with src.backtest.engine,
so agreement between the two is evidence that the engine does what the spec says.
All returns are net of taker fee, slippage and funding. Rules: docs/audit_2026_12_prereg.md.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DAYS_PER_YEAR = 365.25
REGIME_MA_DAYS = 200
FEE_RATE = 5e-4
PRIMARY_SLIPPAGE = 10e-4
TSMOM_LOOKBACK_DAYS = (30, 90, 180)
TSMOM_TARGET_VOL = 0.40
TSMOM_REBALANCE_BAND = 0.2
TSMOM_MIN_BAND_BASE = 0.05
SLOW_ENSEMBLE_WINDOWS = (40, 80, 160)
SLOW_ENSEMBLE_ATR_MULTIPLE = 5.0


@dataclass(frozen=True)
class DonchianSpec:
    window: int = 55
    atr_multiple: float = 3.0
    atr_window: int = 20


@dataclass(frozen=True)
class SimulatedTrade:
    entry_index: int
    exit_index: int
    side: int
    return_on_equity: float


@dataclass(frozen=True)
class SharpeInterval:
    low: float
    high: float
    p_not_positive: float


def load_market_bars(klines_path: Path, funding_path: Path) -> pd.DataFrame:
    """4h bars indexed by open time, with the funding rate settled at each bar open."""
    bars = pd.read_csv(klines_path)
    bars["open_time"] = pd.to_datetime(bars["open_time"], utc=True, format="mixed")
    bars = bars.sort_values("open_time").drop_duplicates("open_time").set_index("open_time")
    funding = pd.read_csv(funding_path)
    funding["funding_time"] = pd.to_datetime(funding["funding_time"], utc=True, format="mixed").dt.floor("s")
    rates = funding.drop_duplicates("funding_time").set_index("funding_time")["funding_rate"]
    prices = bars[["open", "high", "low", "close"]].astype(float)
    return prices.assign(funding_rate=rates.reindex(prices.index).fillna(0.0))


def _donchian_inputs(bars: pd.DataFrame, spec: DonchianSpec) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    previous_close = bars["close"].shift(1)
    true_range = pd.concat(
        [bars["high"] - bars["low"], (bars["high"] - previous_close).abs(), (bars["low"] - previous_close).abs()], axis=1
    ).max(axis=1)
    atr = true_range.ewm(alpha=1 / spec.atr_window, adjust=False, min_periods=spec.atr_window).mean().shift(1)
    upper = bars["high"].rolling(spec.window).max().shift(1)
    lower = bars["low"].rolling(spec.window).min().shift(1)
    open_day = pd.DatetimeIndex(bars.index).floor("D")
    daily_close = bars["close"].groupby(open_day).last()
    daily_sign = np.sign(daily_close - daily_close.rolling(REGIME_MA_DAYS).mean()).fillna(0.0)
    regime = daily_sign.shift(1).fillna(0.0).reindex(open_day)
    return atr.to_numpy(), upper.to_numpy(), lower.to_numpy(), regime.to_numpy().astype(int)


def simulate_donchian(
    bars: pd.DataFrame, spec: DonchianSpec, slippage: float
) -> tuple[pd.Series, list[SimulatedTrade]]:
    atr, upper, lower, regime = _donchian_inputs(bars, spec)
    open_, high, low, close, funding = (
        bars[name].to_numpy() for name in ("open", "high", "low", "close", "funding_rate")
    )
    equity = np.ones(len(bars))
    trades: list[SimulatedTrade] = []
    cash, equity_at_entry = 1.0, 1.0
    side, entry_index = 0, -1
    quantity = entry_price = stop = watermark = 0.0

    for i in range(len(bars)):
        exited = False
        if side != 0:
            cash -= side * quantity * open_[i] * funding[i]
            watermark = max(watermark, high[i - 1]) if side > 0 else min(watermark, low[i - 1])
            trailed = watermark - side * spec.atr_multiple * atr[i]
            stop = max(stop, trailed) if side > 0 else min(stop, trailed)
            if (low[i] <= stop) if side > 0 else (high[i] >= stop):
                fill = (min(stop, open_[i]) if side > 0 else max(stop, open_[i])) * (1 - side * slippage)
                cash += side * quantity * (fill - entry_price) - quantity * fill * FEE_RATE
                trades.append(SimulatedTrade(entry_index, i, side, cash / equity_at_entry - 1))
                side, exited = 0, True
        inputs_ready = not (np.isnan(atr[i]) or np.isnan(upper[i]))
        if side == 0 and not exited and regime[i] != 0 and inputs_ready:
            direction = int(regime[i])
            level = upper[i] if direction > 0 else lower[i]
            if (high[i] >= level) if direction > 0 else (low[i] <= level):
                trigger = max(level, open_[i]) if direction > 0 else min(level, open_[i])
                entry_price = trigger * (1 + direction * slippage)
                equity_at_entry, quantity = cash, cash / entry_price
                cash -= quantity * entry_price * FEE_RATE
                side, entry_index, watermark = direction, i, entry_price
                stop = entry_price - direction * spec.atr_multiple * atr[i]
        equity[i] = cash + side * quantity * (close[i] - entry_price)
    return pd.Series(equity, index=bars.index), trades


def _daily_returns_after_warmup(equity: pd.Series, bars: pd.DataFrame) -> pd.Series:
    daily = equity.resample("1D").last().pct_change().dropna()
    return daily[daily.index >= bars.index[0].floor("D") + pd.Timedelta(days=REGIME_MA_DAYS)]


def baseline_sleeve(bars: pd.DataFrame, slippage: float) -> pd.Series:
    equity, _ = simulate_donchian(bars, DonchianSpec(), slippage)
    return _daily_returns_after_warmup(equity, bars)


def slow_ensemble_sleeve(bars: pd.DataFrame, slippage: float) -> pd.Series:
    members = []
    for window in SLOW_ENSEMBLE_WINDOWS:
        equity, _ = simulate_donchian(bars, DonchianSpec(window, SLOW_ENSEMBLE_ATR_MULTIPLE), slippage)
        members.append(_daily_returns_after_warmup(equity, bars))
    return pd.concat(members, axis=1).mean(axis=1)


def tsmom_sleeve(bars: pd.DataFrame, slippage: float) -> pd.Series:
    """Volatility-targeted momentum: signal from the closed UTC day, held over the next day."""
    close = bars["close"].resample("1D").last()
    funding = bars["funding_rate"].resample("1D").sum()
    returns = close.pct_change()
    signal = pd.concat([np.sign(close / close.shift(n) - 1) for n in TSMOM_LOOKBACK_DAYS], axis=1).mean(axis=1)
    volatility = returns.ewm(span=30, min_periods=30).std() * np.sqrt(365)
    target = (signal * (TSMOM_TARGET_VOL / volatility).clip(upper=1.0)).where(
        close.shift(max(TSMOM_LOOKBACK_DAYS)).notna()
    )
    position, positions = 0.0, []
    for wanted in target.to_numpy():
        band = TSMOM_REBALANCE_BAND * max(abs(position), abs(wanted), TSMOM_MIN_BAND_BASE)
        if not np.isnan(wanted) and abs(wanted - position) > band:
            position = float(wanted)
        positions.append(position)
    decided = pd.Series(positions, index=close.index)
    held = decided.shift(1).fillna(0.0)
    turnover_cost = (decided - held).abs().shift(1).fillna(0.0) * (FEE_RATE + slippage)
    net = held * returns - held * funding - turnover_cost
    return net[net.index >= bars.index[0].floor("D") + pd.Timedelta(days=REGIME_MA_DAYS)]


MAJORS = ("BTCUSDT", "ETHUSDT")
SIX_ASSETS = (*MAJORS, "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT")
Sleeve = Callable[[pd.DataFrame, float], pd.Series]
CONFIGURATIONS: dict[str, tuple[Sleeve, tuple[str, ...]]] = {
    "A baseline BTC+ETH": (baseline_sleeve, MAJORS),
    "B baseline 6 assets": (baseline_sleeve, SIX_ASSETS),
    "C slow ensemble 6 assets": (slow_ensemble_sleeve, SIX_ASSETS),
    "D tsmom ensemble 6 assets": (tsmom_sleeve, SIX_ASSETS),
}


def equal_weight(sleeves: list[pd.Series]) -> pd.Series:
    """Average over the sleeves that are past warm-up on each day (daily rebalanced)."""
    return pd.concat(sleeves, axis=1).mean(axis=1).dropna()


def sharpe_ratio(daily_returns: pd.Series) -> float:
    return float(daily_returns.mean() / daily_returns.std() * np.sqrt(365))


def max_drawdown(daily_returns: pd.Series) -> float:
    equity = (1 + daily_returns).cumprod()
    return float((equity / equity.cummax().clip(lower=1.0) - 1).min())


def bootstrap_sharpe(daily_returns: pd.Series, *, draws: int = 10_000, block_days: int = 20, seed: int = 1) -> SharpeInterval:
    """Circular block bootstrap, which keeps the serial dependence of trend returns inside a block."""
    rng = np.random.default_rng(seed)
    values = daily_returns.to_numpy()
    starts = rng.integers(0, len(values), (draws, len(values) // block_days + 1))
    rows = (starts[:, :, None] + np.arange(block_days)).reshape(draws, -1)[:, : len(values)] % len(values)
    samples = values[rows]
    sharpes = samples.mean(axis=1) / samples.std(axis=1) * np.sqrt(365)
    low, high = np.percentile(sharpes, [2.5, 97.5])
    return SharpeInterval(float(low), float(high), float((sharpes <= 0).mean()))
