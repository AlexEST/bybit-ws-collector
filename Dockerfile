FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src

ENV SYMBOL=BTCUSDT \
    OUTPUT_ROOT=/data/bybit_trades \
    FLUSH_INTERVAL_SECONDS=600 \
    HEARTBEAT_INTERVAL_SECONDS=30 \
    LOG_LEVEL=INFO \
    PYTHONPATH=/app

CMD ["python", "-m", "src.data.bybit.ws_trade_stream"]
