from __future__ import annotations

import math

import numpy as np
import pandas as pd


PERIODS_PER_YEAR = {
    "1h": 24 * 365,
    "2h": 12 * 365,
    "4h": 6 * 365,
    "8h": 3 * 365,
    "12h": 2 * 365,
    "1d": 365,
}


def compute_metrics(
    equity_curve: pd.DataFrame,
    trades: pd.DataFrame,
    timeframe: str,
    *,
    initial_equity: float | None = None,
) -> dict[str, float]:
    """Pass initial_equity when the first bar may already hold a trade; otherwise its close is the base."""
    if equity_curve.empty:
        raise ValueError("Equity curve is empty")

    periods_per_year = PERIODS_PER_YEAR[timeframe]
    base_equity = float(equity_curve["equity"].iloc[0]) if initial_equity is None else initial_equity
    returns = equity_curve["equity"].pct_change().fillna(equity_curve["equity"].iloc[0] / base_equity - 1.0)
    running_max = equity_curve["equity"].cummax().clip(lower=base_equity)
    drawdown = equity_curve["equity"] / running_max - 1.0

    total_return = equity_curve["equity"].iloc[-1] / base_equity - 1.0
    span_days = max(
        (equity_curve["timestamp"].iloc[-1] - equity_curve["timestamp"].iloc[0]).total_seconds() / 86_400.0,
        1e-9,
    )
    years = span_days / 365.25
    cagr = math.nan
    if years > 0.0:
        cagr = equity_curve["equity"].iloc[-1] / base_equity
        cagr = cagr ** (1.0 / years) - 1.0

    volatility = returns.std(ddof=0) * math.sqrt(periods_per_year)
    downside_std = returns.where(returns < 0.0, 0.0).std(ddof=0)
    sharpe = math.nan if returns.std(ddof=0) == 0 else returns.mean() / returns.std(ddof=0) * math.sqrt(periods_per_year)
    sortino = math.nan if downside_std == 0 else returns.mean() / downside_std * math.sqrt(periods_per_year)
    max_drawdown = float(drawdown.min())
    calmar = math.nan if max_drawdown == 0 else cagr / abs(max_drawdown)

    metrics: dict[str, float] = {
        "initial_equity": float(base_equity),
        "final_equity": float(equity_curve["equity"].iloc[-1]),
        "total_return": float(total_return),
        "cagr": float(cagr),
        "annualized_volatility": float(volatility),
        "sharpe": float(sharpe),
        "sortino": float(sortino),
        "max_drawdown": max_drawdown,
        "calmar": float(calmar),
        "bars": float(len(equity_curve)),
        "avg_exposure": float((equity_curve["exposure_notional"] > 0.0).mean()),
    }

    if trades.empty:
        metrics.update(
            {
                "trades": 0.0,
                "win_rate": 0.0,
                "profit_factor": math.nan,
                "avg_trade_return": math.nan,
                "avg_trade_net_pnl": math.nan,
                "fees_total": 0.0,
                "funding_total": 0.0,
                "gross_pnl": 0.0,
                "net_pnl": 0.0,
            }
        )
        return metrics

    winners = trades[trades["net_pnl"] > 0.0]
    losers = trades[trades["net_pnl"] < 0.0]
    gross_profit = winners["net_pnl"].sum()
    gross_loss = losers["net_pnl"].sum()
    profit_factor = math.nan if gross_loss == 0 else gross_profit / abs(gross_loss)

    metrics.update(
        {
            "trades": float(len(trades)),
            "win_rate": float((trades["net_pnl"] > 0.0).mean()),
            "profit_factor": float(profit_factor),
            "avg_trade_return": float(trades["return_pct"].mean()),
            "avg_trade_net_pnl": float(trades["net_pnl"].mean()),
            "fees_total": float(trades["fees"].sum()) if "fees" in trades.columns else 0.0,
            "funding_total": float(trades["funding_pnl"].sum()) if "funding_pnl" in trades.columns else 0.0,
            "gross_pnl": float(trades["gross_pnl"].sum()) if "gross_pnl" in trades.columns else 0.0,
            "net_pnl": float(trades["net_pnl"].sum()),
        }
    )
    return metrics


def metrics_frame(summary_rows: list[dict[str, float]]) -> pd.DataFrame:
    if not summary_rows:
        return pd.DataFrame()
    return pd.DataFrame(summary_rows).replace([np.inf, -np.inf], np.nan)
