from __future__ import annotations

import pandas as pd

from src.data.bybit.fetch_bybit_mark_klines import (
    build_parser,
    default_output_path,
    fetch_bybit_mark_klines_history,
    main,
)
from src.data.bybit.bybit_storage import normalize_bybit_kline_rows


def bybit_mark_rows_to_frame(rows: list[list[str]], *, symbol: str, timeframe: str) -> pd.DataFrame:
    return normalize_bybit_kline_rows(rows, symbol=symbol, timeframe=timeframe, source="mark")

__all__ = ["build_parser", "default_output_path", "fetch_bybit_mark_klines_history", "main", "bybit_mark_rows_to_frame"]

if __name__ == "__main__":
    main()
