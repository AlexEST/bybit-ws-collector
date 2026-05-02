from __future__ import annotations

from pathlib import Path

from src.backtest.engine import BacktestConfig
from src.backtest.run_backtest import load_config_payload
from src.config_utils import normalize_config_payload
from src.data.source_resolver import resolve_data_source_paths


def test_hyro_timeframe_configs_load() -> None:
    for name in ("btc_bybit_hyro_5k_1h.yaml", "btc_bybit_hyro_5k_2h.yaml", "btc_bybit_hyro_5k_4h.yaml"):
        path = Path("configs/hyrotrader") / name
        payload = load_config_payload(path)
        resolved = resolve_data_source_paths(payload)
        normalized = normalize_config_payload(resolved)
        config = BacktestConfig.from_dict(normalized)
        assert config.symbol == "BTCUSDT"
        assert config.strategy.donchian_window > 0
        assert config.strategy.atr_multiplier > 0.0
