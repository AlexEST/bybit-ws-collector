"""Descriptive numbers quoted in docs/audit_2026_12_report.md. Nothing here feeds a decision rule.

Run from the repo root: python -m src.research.audit_diagnostics
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import src.features.indicators as indicators
from src.backtest.engine import BacktestResult
from src.backtest.run_backtest import load_config_payload, run_backtest_from_frames
from src.data.storage import load_funding, load_klines
from src.research import cft_two_phase_gate, dual_asset_hyro_gate
from src.research.audit_strategies import (
    CONFIGURATIONS,
    PRIMARY_SLIPPAGE,
    SIX_ASSETS,
    DonchianSpec,
    equal_weight,
    load_market_bars,
    max_drawdown,
    sharpe_ratio,
    simulate_donchian,
)
from src.research.run_audit_holdout import DEVELOPMENT_START, FORWARD_END, FORWARD_START

CONFIG_DIR = Path("configs/multi_asset")
AUDIT_BYBIT = Path("data/raw/audit_2026_12/bybit")
FIVE_MINUTE_BARS = Path("data/raw/bybit_ccxt/ohlcv/BTCUSDT_5m.csv")
GATE_START = pd.Timestamp("2025-01-01", tz="UTC")
INITIAL_BALANCE = 5000.0
FIXED_RESAMPLE = indicators.resample_ohlcv_from_close_time


def published_resample(bars: pd.DataFrame, regime_timeframe: str, base_timeframe: str) -> pd.DataFrame:
    """The pre-fix binning, kept only to measure how much the lookahead was worth."""
    keyed = bars.assign(effective_time=bars["open_time"] + indicators.TIMEFRAME_TO_DELTA[base_timeframe])
    aggregations = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    binned = keyed.set_index("effective_time").resample(indicators.TIMEFRAME_TO_FREQ[regime_timeframe])
    return binned.agg(aggregations).dropna().reset_index()


def run_engine(
    config_name: str, *, published_regime: bool, slippage_bps: float | None = None, warm_start: pd.Timestamp | None = None
) -> BacktestResult:
    indicators.resample_ohlcv_from_close_time = published_resample if published_regime else FIXED_RESAMPLE
    payload = load_config_payload(CONFIG_DIR / config_name)
    if slippage_bps is not None:
        payload["execution"]["slippage_bps"] = slippage_bps
    load_from = None if warm_start is not None else payload["start"]
    klines = load_klines(Path(payload["data"]["klines_path"]), start=load_from)
    funding = load_funding(Path(payload["data"]["funding_path"]), start=load_from)
    _, outcome = run_backtest_from_frames(payload, klines, funding, start_trading_at=warm_start)
    return outcome


def leak_row(task: tuple[str, float, bool]) -> dict[str, Any]:
    asset, slippage_bps, published = task
    metrics = run_engine(f"{asset}_donchian_4h_bybit.yaml", published_regime=published, slippage_bps=slippage_bps).metrics
    return {
        "asset": asset,
        "slippage_bps": slippage_bps,
        "regime": "published" if published else "fixed",
        "trades": int(metrics["trades"]),
        "return_pct": 100 * metrics["total_return"],
        "profit_factor": metrics["profit_factor"],
        "max_dd_pct": 100 * metrics["max_drawdown"],
    }


def risk_reduced_row(variant: tuple[str, str, bool]) -> dict[str, Any]:
    label, config_suffix, published = variant
    runs = [run_engine(f"{a}_donchian_{config_suffix}.yaml", published_regime=published) for a in ("btc", "eth")]
    combined = dual_asset_hyro_gate._combine_equity(runs[0].equity_curve, runs[1].equity_curve).set_index("timestamp")["equity"]
    trades = pd.concat([run.trades for run in runs])["net_pnl"]
    years = (combined.index[-1] - combined.index[0]).days / 365.25
    at_peak = combined.index[combined >= combined.cummax()]
    underwater = pd.Series(at_peak.append(combined.index[-1:])).diff().max()
    drawdown = combined / combined.cummax() - 1
    year_end = combined.groupby(combined.index.year).last()
    return {
        "variant": label,
        "return_pct": 100 * (combined.iloc[-1] / INITIAL_BALANCE - 1),
        "cagr_pct": 100 * ((combined.iloc[-1] / INITIAL_BALANCE) ** (1 / years) - 1),
        "sharpe": sharpe_ratio(combined.resample("1D").last().pct_change().dropna()),
        "max_dd_pct": 100 * drawdown.min(),
        "max_dd_day": drawdown.idxmin().date(),
        "lowest_equity": combined.min(),
        "underwater_days": underwater.days,
        "trades": len(trades),
        "profit_factor": trades[trades > 0].sum() / -trades[trades < 0].sum(),
        **(100 * (year_end / year_end.shift(fill_value=INITIAL_BALANCE) - 1)).to_dict(),
    }


def gate_row(variant: tuple[str, bool, bool]) -> dict[str, Any]:
    label, published, warm = variant
    start = GATE_START if warm else None
    runs = [run_engine(f"{a}_donchian_hyro_gate.yaml", published_regime=published, warm_start=start) for a in ("btc", "eth")]
    curves = [run.equity_curve[run.equity_curve["timestamp"] >= GATE_START].reset_index(drop=True) for run in runs]
    trades = [run.trades.copy() for run in runs]
    hyro = dual_asset_hyro_gate._evaluate_gate(dual_asset_hyro_gate._combine_equity(*curves), *trades)
    simulation = cft_two_phase_gate.simulate_active_enforcement(cft_two_phase_gate._combine_equity(*curves))
    cft = cft_two_phase_gate.evaluate_gate(simulation, *trades)

    def failing(gate: dict[str, Any]) -> str:
        return ", ".join(f"{name}={item['value']}" for name, item in gate["gate"].items() if not item["pass"])

    return {"variant": label, "hyro": hyro["verdict"], "hyro_failing": failing(hyro), "cft": cft["verdict"], "cft_failing": failing(cft)}


def concentration_row(symbol: str) -> dict[str, Any]:
    bars = load_market_bars(AUDIT_BYBIT / f"{symbol}_4h.csv", AUDIT_BYBIT / f"{symbol}_funding.csv")
    bars = bars.loc[DEVELOPMENT_START : FORWARD_START - pd.Timedelta(hours=4)]
    equity, trades = simulate_donchian(bars, DonchianSpec(), PRIMARY_SLIPPAGE)
    returns = np.sort([trade.return_on_equity for trade in trades])[::-1]
    return {
        "symbol": symbol,
        "trades": len(trades),
        "return_pct": 100 * (equity.iloc[-1] - 1),
        "without_best_5_pct": 100 * (np.prod(1 + returns[5:]) - 1),
    }


def grid_row(task: tuple[str, int, float]) -> dict[str, Any]:
    symbol, window, atr_multiple = task
    bars = load_market_bars(AUDIT_BYBIT / f"{symbol}_4h.csv", AUDIT_BYBIT / f"{symbol}_funding.csv")
    bars = bars.loc[DEVELOPMENT_START : FORWARD_START - pd.Timedelta(hours=4)]
    equity, _ = simulate_donchian(bars, DonchianSpec(window, atr_multiple), PRIMARY_SLIPPAGE)
    return {"symbol": symbol, "window": window, "atr": atr_multiple, "sharpe": sharpe_ratio(equity.resample("1D").last().pct_change().dropna())}


def entry_bar_stop_summary() -> str:
    """Replay on 5m bars the entry bars whose range reached the initial stop, which the engine does not check."""
    bars = load_market_bars(AUDIT_BYBIT / "BTCUSDT_4h.csv", AUDIT_BYBIT / "BTCUSDT_funding.csv")
    bars = bars.loc[DEVELOPMENT_START : FORWARD_START - pd.Timedelta(hours=4)]
    trades = run_engine("btc_donchian_4h_bybit.yaml", published_regime=False, slippage_bps=PRIMARY_SLIPPAGE * 1e4).trades
    minutes = pd.read_csv(FIVE_MINUTE_BARS, usecols=["timestamp", "high", "low"])
    minutes.index = pd.to_datetime(minutes["timestamp"], utc=True, format="mixed")
    ambiguous = stopped = 0
    for trade in trades.itertuples():
        long = trade.side == "long"
        bar = bars.loc[trade.entry_time]
        if (bar["low"] > trade.entry_stop_initial) if long else (bar["high"] < trade.entry_stop_initial):
            continue
        ambiguous += 1
        inside = minutes.loc[trade.entry_time : trade.entry_time + pd.Timedelta(hours=3, minutes=55)]
        triggered = inside["high"] >= trade.entry_signal_price if long else inside["low"] <= trade.entry_signal_price
        after = inside.iloc[int(np.argmax(triggered.to_numpy())) + 1 :]
        stopped += bool((after["low"] <= trade.entry_stop_initial).any() if long else (after["high"] >= trade.entry_stop_initial).any())
    return f"{len(trades)} BTC trades, {ambiguous} entry bars reach the stop, {stopped} really stopped after entry"


def sleeve_returns(task: tuple[str, str]) -> tuple[str, pd.Series]:
    configuration, symbol = task
    bars = load_market_bars(AUDIT_BYBIT / f"{symbol}_4h.csv", AUDIT_BYBIT / f"{symbol}_funding.csv").loc[DEVELOPMENT_START:]
    if configuration == "buy and hold":
        held = bars["close"].resample("1D").last().pct_change() - bars["funding_rate"].resample("1D").sum()
        return configuration, held[held.index >= bars.index[0].floor("D") + pd.Timedelta(days=200)]
    return configuration, CONFIGURATIONS[configuration][0](bars, PRIMARY_SLIPPAGE)


def benchmark_table(sleeves: list[tuple[str, pd.Series]]) -> pd.DataFrame:
    portfolios = {name: equal_weight([r for label, r in sleeves if label == name]) for name in dict.fromkeys(n for n, _ in sleeves)}
    market = portfolios["buy and hold"]
    rows = []
    for name, returns in portfolios.items():
        for period, days in {"Bybit all": returns.index <= FORWARD_END, "forward": (returns.index >= FORWARD_START) & (returns.index <= FORWARD_END)}.items():
            window = returns[days]
            rows.append(
                {
                    "portfolio": name,
                    "period": period,
                    "return_pct": 100 * ((1 + window).prod() - 1),
                    "sharpe": sharpe_ratio(window),
                    "max_dd_pct": 100 * max_drawdown(window),
                    "beta_to_hold": window.cov(market) / market.reindex(window.index).var(),
                }
            )
    return pd.DataFrame(rows)


def main() -> None:
    pd.set_option("display.width", 220, "display.max_colwidth", 80)
    assets = [symbol.removesuffix("USDT").lower() for symbol in SIX_ASSETS]
    variants = [("as published", True, False), ("fixed regime", False, False), ("fixed regime, warm MA200", False, True)]
    sizes = [("4h as published", "riskreduced_full", True), ("4h", "riskreduced_full", False), ("1d", "1d_riskreduced", False)]
    grid = [(s, w, m) for s in SIX_ASSETS[:2] for w in (20, 40, 55, 80, 120) for m in (2.0, 3.0, 4.0, 5.0)]
    held = [(name, symbol) for name, (_, symbols) in CONFIGURATIONS.items() for symbol in symbols] + [("buy and hold", s) for s in SIX_ASSETS]
    with ProcessPoolExecutor(max_workers=8) as pool:
        leak = pool.map(leak_row, [(a, s, p) for a in assets for s in (5.0, 10.0) for p in (True, False)])
        reduced = pool.map(risk_reduced_row, sizes)
        gates = pool.map(gate_row, variants)
        entry_bar = pool.submit(entry_bar_stop_summary)
        concentration = pool.map(concentration_row, SIX_ASSETS)
        cells = pool.map(grid_row, grid)
        sleeves = pool.map(sleeve_returns, held)
        tables = {
            "Regime lookahead, full history": pd.DataFrame(leak),
            "BTC+ETH at 0.20 size": pd.DataFrame(reduced),
            "Prop-firm gates": pd.DataFrame(gates),
            "Trade concentration": pd.DataFrame(concentration),
            "Parameter neighbourhood, Sharpe": pd.DataFrame(cells).pivot(index=["symbol", "window"], columns="atr", values="sharpe"),
            "Against buy and hold, 10 bps": benchmark_table(list(sleeves)),
        }
        print("Entry-bar stop:", entry_bar.result())
    for title, table in tables.items():
        print(f"\n## {title}\n{table.round(2).to_string()}")


if __name__ == "__main__":
    main()
