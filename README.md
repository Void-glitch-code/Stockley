# Stockley

**A stock market platform built for people who are new to investing — not a trading signal generator.**
<img width="1908" height="903" alt="Screenshot 2026-08-07 190212" src="https://github.com/user-attachments/assets/d7deb245-7f2a-4916-90cb-45121dd83d3b" />


Stockley shows real historical data across 30 US and Indian (NSE/BSE) stocks, evaluates its own forecasts honestly, and tries to teach the fundamentals along the way instead of pretending to have an edge it doesn't.

## Why Stockley exists

Most "AI stock predictor" projects sell confidence. They show you a chart with a green line going up and quietly bury the part where the model doesn't actually beat a coin flip. Stockley is built the opposite way: the model's real, backtested performance is shown right on the dashboard, wins and losses both, because that's the only way a beginner can learn to trust — or correctly *not* trust — a forecast.

The product philosophy in one line: **diversification over stock-picking.** Stockley isn't trying to convince you it can predict the market. It's trying to teach you how markets actually behave, using its own (imperfect) predictions as a live case study.

## Features

- **Dashboard** — top global stocks, today's market movers (gainers/losers)
- **Forecast** — candlestick + volume chart, multi-horizon forecast with a widening uncertainty fan, live TradingView view, peer comparison, raw data table
- **Performance** — trailing returns, rolling volatility, 52-week range
- **Watchlist** — auth-gated, add/remove stocks you're tracking
- **Learn** *(in progress)* — glossary, an investing-basics primer for the India market, and a risk-profile quiz

## Model performance (honest, by design)

A full walk-forward backtest was run across all 30 stocks, comparing each model against a naive baseline (predict "no change" / persistence).

| Model | Task | Accuracy vs. naive baseline |
|---|---|---|
| Ridge Regression | Price regression | **[X]%** *(fill in your backtest number)* |
| Random Forest | Price regression | **[X]%** |
| Gradient Boosting | Price regression | **[X]%** |
| Direction model (up/down) | Classification | **[X]%** *(baseline: 50%)* |

> **Bottom line:** across the full 30-stock backtest, neither the regression models nor the direction model reliably beat the naive baseline by a meaningful margin. That result is surfaced directly in the app (see the ticker tape) instead of hidden — Stockley would rather be useful and honest than impressive and wrong.
> <img width="1640" height="713" alt="Screenshot 2026-08-07 190336" src="https://github.com/user-attachments/assets/2532655a-044c-4187-9e69-bc2f0fec2d42" />

## Tech stack

| Layer | Stack |
|---|---|
| Backend | FastAPI, Python 3.10.11 |
| Database | PostgreSQL |
| ML | scikit-learn — Ridge Regression, Random Forest, Gradient Boosting, walk-forward backtesting, CV-based model selection |
| Frontend | Plain HTML/CSS/JS — no framework, no build step, no npm |
| Charts | lightweight-charts, Chart.js, TradingView widget |


## Data

30 stocks: 10 Indian (.BSE) + 10 Indian (.NS) + 10 global (Tesla, Oracle, Microsoft, JPMorgan, Google, Apple, NVIDIA, Meta, Intel, AMD), sourced from Alpha Vantage (rate-limited free tier) with manual CSV backfill from NSE India and Nasdaq.com where the API's free tier fell short.

## Project layout

```
stockley/
├── backend/
│   └── app/
│       ├── authentication/
│       ├── ml/
│       ├── routes/
│       ├── utils/
│       ├── data_import/
│       ├── database.py
│       ├── main.py
│       ├── models.py
│       ├── schemas.py
│       ├── schemas_auth.py
│       └── security.py
├── stockley frontend/
│   ├── js/
│   ├── index.html
│   └── style.css
├── init_db.py
├── requirements.txt
└── README.md
```

## Project status

Backend, ML pipeline, and frontend are complete. **Deployment incoming** — Docker (backend, frontend, Postgres) followed by Railway/Vercel.

You'll need Python 3.10.11, a local PostgreSQL instance, and an Alpha Vantage API key.

```bash
# backend
cd backend
pip install -r requirements.txt
# set your DB connection string and Alpha Vantage key (see .env.example)
uvicorn app.main:app --reload

# frontend
cd "stockley frontend"
# no build step — just serve the static files, e.g.
python -m http.server 5500
```

Adjust the two commands above to match your actual entrypoint/folder names if they differ.

## Disclaimer

Stockley is an educational project. Forecasts are shown with their actual, backtested track record — including where they fail to beat a naive baseline. Nothing here is investment advice.
