from __future__ import annotations

import pandas as pd

from src.data.bybit.fetch_bybit_klines import (
    build_parser,
    default_output_path,
    fetch_bybit_klines_history,
    main,
)
from src.data.bybit.bybit_storage import normalize_bybit_kline_rows


def bybit_kline_rows_to_frame(rows: list[list[str]], *, symbol: str, timeframe: str) -> pd.DataFrame:
    frame = normalize_bybit_kline_rows(rows, symbol=symbol, timeframe=timeframe, source="last")
    if "quote_asset_volume" not in frame.columns:
        if rows:
            raw = pd.DataFrame(rows)
            if raw.shape[1] >= 7:
                raw = raw.iloc[:, [0, 6]]
                raw.columns = ["open_time_ms", "quote_asset_volume"]
                raw["open_time_ms"] = pd.to_numeric(raw["open_time_ms"], errors="coerce")
                raw["open_time"] = pd.to_datetime(raw["open_time_ms"], unit="ms", utc=True)
                raw["quote_asset_volume"] = pd.to_numeric(raw["quote_asset_volume"], errors="coerce")
                frame = frame.merge(raw[["open_time", "quote_asset_volume"]], on="open_time", how="left")
            else:
                frame["quote_asset_volume"] = pd.NA
        else:
            frame["quote_asset_volume"] = pd.NA
    return frame.sort_values("open_time").reset_index(drop=True)

__all__ = ["build_parser", "default_output_path", "fetch_bybit_klines_history", "main", "bybit_kline_rows_to_frame"]

if __name__ == "__main__":
    main()
