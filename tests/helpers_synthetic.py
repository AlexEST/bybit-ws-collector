from __future__ import annotations

import pandas as pd


def make_synthetic_bars() -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    start = pd.Timestamp("2024-01-01 00:00:00+00:00")
    price = 100.0
    for index in range(48):
        if index < 30:
            close = 100 + index * 1.5
        elif index < 36:
            close = 145 + (index - 30) * 2.0
        elif index < 42:
            close = 157 - (index - 36) * 3.0
        else:
            close = 139 - (index - 42) * 2.0
        open_price = price
        high = max(open_price, close) + 1.0
        low = min(open_price, close) - 1.0
        rows.append(
            {
                "open_time": start + pd.Timedelta(hours=4 * index),
                "open": open_price,
                "high": high,
                "low": low,
                "close": close,
                "volume": 1.0,
                "close_time": start + pd.Timedelta(hours=4 * (index + 1)),
                "quote_asset_volume": 1.0,
                "number_of_trades": 1,
                "taker_buy_base_volume": 0.5,
                "taker_buy_quote_volume": 0.5,
                "ignore": 0,
            }
        )
        price = close
    bars = pd.DataFrame(rows)
    funding = pd.DataFrame(
        {
            "symbol": ["BTCUSDT", "BTCUSDT"],
            "funding_time": [start + pd.Timedelta(hours=80), start + pd.Timedelta(hours=112)],
            "funding_rate": [0.001, 0.001],
            "mark_price": [120.0, 140.0],
        }
    )
    return bars, funding


def make_payload(*, fee_rate: float, slippage_bps: float, funding_multiplier: float = 1.0) -> dict[str, object]:
    return {
        "symbol": "BTCUSDT",
        "market": "binance_usdm_futures",
        "timeframe": "4h",
        "start": "2024-01-01",
        "end": None,
        "data": {
            "klines_path": "unused.csv",
            "funding_path": "unused.csv",
            "processed_dir": "data/processed",
        },
        "execution": {
            "initial_cash": 10000.0,
            "position_size_fraction": 1.0,
            "leverage": 1.0,
            "fee_rate": fee_rate,
            "slippage_bps": slippage_bps,
            "tick_size": 0.1,
            "step_size": 0.001,
            "funding_multiplier": funding_multiplier,
        },
        "risk": {},
        "strategy": {
            "regime_timeframe": "1d",
            "regime_ma_window": 3,
            "donchian_window": 3,
            "atr_window": 3,
            "atr_multiplier": 2.0,
            "direction": "both",
        },
        "report": {
            "run_name": "synthetic",
            "save_processed_dataset": False,
        },
    }
