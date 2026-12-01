# Stock & Forex Dashboard

A personal stock and forex analysis dashboard, inspired by
hutuleac's Stock Analysis Dashboard. Python builds the data; a static web page
(coming in step 3) shows it on GitHub Pages.

## Step 1: data pipeline (done)

```bash
pip install -r requirements.txt

# manage your watchlist
python -m pipeline.watchlist list
python -m pipeline.watchlist add stocks TSLA META
python -m pipeline.watchlist remove stocks MSFT
python -m pipeline.watchlist add forex EUR/GBP      # stored as EURGBP

# download data -> data/snapshot.json and data/macro.json
python -m pipeline.fetch

# tests
python -m pytest -q
```

Data sources (no API keys needed):

| What | Source |
|---|---|
| Stock prices (2 years daily), quote, fundamentals (P/E, PEG, growth, margins, sector…) | Yahoo Finance via `yfinance` |
| Forex pairs (EURUSD, EURRON…) | Yahoo Finance (`EURUSD=X`) |
| Benchmark for relative strength | SPY |
| Macro: CPI, Fed funds, unemployment, 10Y-2Y curve, HY credit spread, 10Y yield | FRED public CSV |
| Market fear gauge | VIX (`^VIX`) |

**FRED API key (free, recommended):** FRED's public download often times out
from GitHub's servers. Get a free key at https://fred.stlouisfed.org/docs/api/api_key.html
and add it in the repo under Settings → Secrets and variables → Actions as
`FRED_API_KEY`. Locally: `export FRED_API_KEY=...` before running the fetch.

If one ticker fails, the others still save; failures are listed in the log and
kept in the JSON with an `error` field.

## Roadmap
1. Data pipeline ✅
2. Analysis engine: indicators (RSI, MACD, EMAs, ATR, Bollinger, RS vs SPY) and an explained score
3. Dashboard page: watchlist with add/remove, detail panel with chart, forex section, market context
4. Daily GitHub Action + GitHub Pages hosting
