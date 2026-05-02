from __future__ import annotations

import pandas as pd

from src.data.bybit.fetch_bybit_funding import build_parser, fetch_bybit_funding_history, main
from src.data.bybit.bybit_storage import normalize_bybit_funding_rows


def funding_rows_to_frame(rows: list[dict[str, str]]) -> pd.DataFrame:
    return normalize_bybit_funding_rows(rows, symbol="BTCUSDT")


__all__ = ["build_parser", "fetch_bybit_funding_history", "funding_rows_to_frame", "main"]

if __name__ == "__main__":
    main()
