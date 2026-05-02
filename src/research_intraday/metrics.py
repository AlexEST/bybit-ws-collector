from __future__ import annotations

import math
from typing import Any

import pandas as pd


def _safe_profit_factor(trades: pd.DataFrame) -> float:
    if trades.empty:
        return float("nan")
    wins = trades.loc[trades["net_pnl"] > 0, "net_pnl"].sum()
    losses = trades.loc[trades["net_pnl"] < 0, "net_pnl"].sum()
    if losses == 0:
        return float("nan")
    return float(wins / abs(losses))


def _days_to_target(equity: pd.DataFrame, target_equity: float) -> int | None:
    if equity.empty:
        return None
    frame = equity.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame["date"] = frame["timestamp"].dt.floor("D")
    daily_close = frame.groupby("date", as_index=False).agg(equity=("equity", "last"))
    reached = daily_close[daily_close["equity"] >= target_equity]
    if reached.empty:
        return None
    return int((reached.iloc[0]["date"] - daily_close.iloc[0]["date"]).days + 1)


def compute_intraday_metrics(
    *,
    trades: pd.DataFrame,
    equity: pd.DataFrame,
    daily_metrics: pd.DataFrame,
    initial_equity: float,
    target_profit_pct: float = 10.0,
    meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if equity.empty:
        raise ValueError("Equity frame is empty")
    frame = equity.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="mixed")
    frame = frame.sort_values("timestamp").reset_index(drop=True)
    final_equity = float(frame["equity"].iloc[-1])
    total_return_pct = (final_equity / initial_equity - 1.0) * 100.0

    frame["running_peak"] = frame["equity"].cummax()
    frame["dd_pct_raw"] = (frame["equity"] / frame["running_peak"] - 1.0) * 100.0
    max_drawdown_pct = float(frame["dd_pct_raw"].min()) if not frame.empty else float("nan")

    max_daily_drawdown_pct = float(-daily_metrics["daily_drawdown_pct"].max()) if not daily_metrics.empty else float("nan")
    win_rate_pct = float((trades["net_pnl"] > 0).mean() * 100.0) if not trades.empty else 0.0
    profit_factor = _safe_profit_factor(trades)
    average_rr = float(pd.to_numeric(trades["realized_rr"], errors="coerce").mean()) if not trades.empty else float("nan")
    number_of_trades = int(len(trades))

    frame["date"] = frame["timestamp"].dt.floor("D")
    daily_close = frame.groupby("date", as_index=False).agg(equity=("equity", "last"))
    daily_close["ret"] = daily_close["equity"].pct_change().fillna(0.0)
    if len(daily_close) > 1 and daily_close["ret"].std(ddof=0) > 0:
        sharpe = float(daily_close["ret"].mean() / daily_close["ret"].std(ddof=0) * math.sqrt(365))
    else:
        sharpe = float("nan")

    target_equity = initial_equity * (1.0 + target_profit_pct / 100.0)
    days_to_target = _days_to_target(frame[["timestamp", "equity"]], target_equity)
    target_reached = days_to_target is not None

    trading_days = len(daily_close)
    avg_trades_per_day = float(number_of_trades / trading_days) if trading_days > 0 else 0.0
    valid_trading_days = int(pd.to_datetime(trades["exit_time"], utc=True, format="mixed").dt.floor("D").nunique()) if not trades.empty else 0
    avg_duration = float(pd.to_numeric(trades["bars_held"], errors="coerce").mean()) if not trades.empty else float("nan")
    med_duration = float(pd.to_numeric(trades["bars_held"], errors="coerce").median()) if not trades.empty else float("nan")

    long_trades = trades[trades["side"] == "long"] if not trades.empty else pd.DataFrame()
    short_trades = trades[trades["side"] == "short"] if not trades.empty else pd.DataFrame()
    meta = meta or {}

    return {
        "total_return_pct": float(total_return_pct),
        "win_rate_pct": float(win_rate_pct),
        "profit_factor": float(profit_factor),
        "max_drawdown_pct": float(max_drawdown_pct),
        "max_daily_drawdown_pct": float(max_daily_drawdown_pct),
        "average_rr_achieved": float(average_rr),
        "number_of_trades": number_of_trades,
        "sharpe_ratio": float(sharpe),
        "days_to_reach_10pct_profit_target": days_to_target,
        "target_reached": bool(target_reached),
        "daily_dd_stop_count": int(meta.get("daily_dd_stop_count", 0)),
        "total_dd_stop_triggered": bool(meta.get("total_dd_stop_triggered", False)),
        "avg_trades_per_day": float(avg_trades_per_day),
        "valid_trading_days": valid_trading_days,
        "avg_trade_duration_bars": float(avg_duration),
        "median_trade_duration_bars": float(med_duration),
        "fees_total": float(pd.to_numeric(trades["fees"], errors="coerce").sum()) if not trades.empty else 0.0,
        "net_pnl": float(pd.to_numeric(trades["net_pnl"], errors="coerce").sum()) if not trades.empty else 0.0,
        "gross_pnl": float(pd.to_numeric(trades["gross_pnl"], errors="coerce").sum()) if not trades.empty else 0.0,
        "long_trades": int(len(long_trades)),
        "short_trades": int(len(short_trades)),
        "long_pnl": float(pd.to_numeric(long_trades["net_pnl"], errors="coerce").sum()) if not long_trades.empty else 0.0,
        "short_pnl": float(pd.to_numeric(short_trades["net_pnl"], errors="coerce").sum()) if not short_trades.empty else 0.0,
    }
