# Railway Deploy: Bybit WS Trade Collector

Deploys [src/data/bybit/ws_trade_stream.py](../src/data/bybit/ws_trade_stream.py) as an always-on Railway service that streams Bybit publicTrade WebSocket → daily Parquet on a persistent volume. Hobby-plan-friendly. No API keys required.

## What gets deployed

- **Image:** `python:3.13-slim` from [Dockerfile](../Dockerfile), only `src/` + `requirements.txt` shipped.
- **Process:** `python -m src.data.bybit.ws_trade_stream`. Reads config from env vars.
- **Persistent volume:** mounted at `/data` (configured via Railway dashboard). Output goes to `/data/bybit_trades/<YYYY-MM-DD>.parquet`, heartbeats to `/data/bybit_trades/_heartbeats.csv`.
- **Restart policy:** `ALWAYS` with up to 1000 retries (set in [railway.json](../railway.json)). On WS errors the in-process reconnect loop handles it; the process-level restart is a fallback for fatal errors.
- **Logs:** stderr → Railway logs. INFO level by default.

Resource footprint: ~50-80 MB RAM, near-zero CPU off-peak. Storage growth ~50-100 MB / day for `BTCUSDT` (varies with market activity). Hobby plan 5 GB volume covers ~50-100 days; archive or upgrade after that.

## One-time setup

### 1. Install Railway CLI

```powershell
npm install -g @railway/cli
# or via PowerShell installer:
iwr -useb https://railway.com/install.ps1 | iex
```

Verify:

```powershell
railway --version
```

### 2. Authenticate

```powershell
railway login
```

This opens a browser. After login, the CLI is bound to your account.

### 3. Create the Railway project + service

From the repo root (`e:/01_CODE/01_TRADING/BINANCE_STRATEGY_RESEARCH`):

```powershell
railway init
```

When prompted:
- Project name: `bybit-ws-collector` (or whatever you prefer).
- Empty project (no template).

This writes a `.railway/` link in the local folder. Do NOT commit it; it's per-machine credential metadata.

### 4. Attach a persistent volume

Railway volumes can only be created via dashboard (CLI doesn't support it as of 2026):

1. Open your Railway project in the dashboard.
2. Click the service → **Variables** tab is where env vars live; we want **Settings → Volumes**.
3. Click **+ Volume**.
4. **Name:** `bybit-trades-data`
5. **Mount path:** `/data`
6. Size: start with 5 GB (hobby plan default). Upgrade only when needed.

### 5. Set environment variables (optional, defaults are in Dockerfile)

In dashboard → service → Variables, add (all optional — sensible defaults shipped in Dockerfile):

| Variable | Default | Notes |
|---|---|---|
| `SYMBOL` | `BTCUSDT` | Any Bybit linear-perp symbol |
| `OUTPUT_ROOT` | `/data/bybit_trades` | Must be inside the mounted volume |
| `FLUSH_INTERVAL_SECONDS` | `600` | Lower = more frequent disk writes |
| `HEARTBEAT_INTERVAL_SECONDS` | `30` | Heartbeat row cadence |
| `MAX_BUFFER_ROWS` | `200000` | Force flush when buffer hits this |
| `LOG_LEVEL` | `INFO` | `DEBUG` if troubleshooting |

### 6. Deploy

```powershell
railway up
```

This packs the local repo (respecting [.dockerignore](../.dockerignore)), uploads, builds the Docker image, and starts the service. First build takes ~2-3 minutes; subsequent deploys are ~30 seconds.

## Verifying the deploy

### Watch logs

```powershell
railway logs
```

Expected first messages within 10 seconds of start:

```
INFO bybit_ws_trade_stream: Connected to wss://stream.bybit.com/v5/public/linear
INFO bybit_ws_trade_stream: Flushed buffer: {'YYYY-MM-DD': N}
```

### Check volume contents

```powershell
railway run ls /data/bybit_trades
railway run wc -l /data/bybit_trades/_heartbeats.csv
```

`railway run` opens a one-off shell inside the deployed container. After ~10 minutes you should see at least one `<today>.parquet` and several heartbeat rows.

### Pull the first full day for sanity check

After a UTC midnight rollover, fetch the closed day's parquet locally:

```powershell
# in repo root, with Railway CLI authenticated:
railway run cp /data/bybit_trades/<YYYY-MM-DD>.parquet /app/exported.parquet
# then download via the dashboard's "Download File" feature, OR mount-pull via railway volume tools
```

A simpler pattern: add a temporary one-shot service that runs `aws s3 cp` / `rclone copy` to your bucket. Or: keep the daily file, and when you're ready to analyze, run the sanity-check **inside** Railway:

```powershell
railway run python -m src.research_intraday.bybit_trades_sanity_check --day <YYYY-MM-DD> --trades-root /data/bybit_trades --daily-klines /app/data/raw/bybit/klines/BTCUSDT_1d.csv
```

Note: the daily klines CSV is excluded from the Docker image by [.dockerignore](../.dockerignore). If you want the sanity check fully self-contained on Railway, either edit `.dockerignore` to include `data/raw/bybit/klines/BTCUSDT_1d.csv`, or run sanity-check locally on a downloaded parquet.

### Day-1 sanity check (local path, recommended)

After the first full UTC day:

1. Download `data/bybit_trades/<YYYY-MM-DD>.parquet` from the Railway volume to your local repo at `data/live/bybit_trades/`.
2. Run:

```powershell
python -m src.research_intraday.bybit_trades_sanity_check --day <YYYY-MM-DD> --trades-root data/live/bybit_trades
```

Expected output: `Agreement: agree` if `taker_side` parsing is correct on a non-flat day. If `disagree`, **stop further work and inspect the parser** before computing CVD or anything downstream.

## Operations

### Tail recent heartbeats

```powershell
railway run python -c "import pandas as pd; print(pd.read_csv('/data/bybit_trades/_heartbeats.csv').tail(20))"
```

Look for:
- Long gaps between consecutive `heartbeat` events (> 90s) = WS connection stalled.
- Frequent `disconnected` / `reconnect_scheduled` pairs = network instability or Bybit-side rate-limit.
- `flushed_day` events at expected ~10-min cadence = normal.

### Stop the service

```powershell
railway down
# or via dashboard → service → Settings → Pause
```

### Redeploy after code changes

```powershell
railway up
```

### Rotate / archive old days

After ~50 days, prune oldest parquet files (or move to local archive) to stay inside 5 GB:

```powershell
railway run python -c "from pathlib import Path; from datetime import date, timedelta; cutoff = (date.today() - timedelta(days=45)).isoformat(); [p.unlink() for p in Path('/data/bybit_trades').glob('*.parquet') if p.stem < cutoff]"
```

Test the cutoff string locally first — there is no undo.

## Cost estimate (Hobby plan)

- Service runtime: ~$5/month for always-on container at this footprint.
- Volume: 5 GB free, $0.25/GB/mo above. At 80 MB/day the 5 GB free tier holds ~62 days.
- Egress: trivial (only outgoing pings/subscriptions, no API).

Total: **~$5/mo** for the first 1-2 months, until you decide to scale up the volume or move to a longer retention.

## Pre-flight checklist before pushing the gate

After 2-3 days of clean collection:

- [ ] No long heartbeat gaps (`max_gap_seconds < 90`)
- [ ] At least 2 days have closed Parquet files
- [ ] Day-1 sanity check passes (`agreement: agree` on a strong-trend day)
- [ ] Trade counts plausible (BTCUSDT typically 0.5–2M trades/day)
- [ ] No `disconnected` events without a corresponding `reconnect_scheduled`

If all green → infrastructure passes the gate; CVD analysis pipeline is the next experiment.

If any fail → fix infra before any signal claim. The whole point of the gate is to avoid building analysis on a broken foundation.
