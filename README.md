# 📈 Stockley

**A stock market platform for people who are new to investing — not a trading signal generator.**

Stockley tracks 30 stocks (India + global), serves real historical data through a FastAPI backend, and layers on forecasting, performance analytics, and live TradingView charts through a Streamlit frontend. The ML side is built and evaluated the way you'd want a real quant pipeline evaluated — and it's honest about what it did and didn't find.

---

## Why this exists

Most beginner-facing stock apps either (a) pretend to predict the market with unjustified confidence, or (b) are just a data viewer with no real analysis underneath. Stockley is an attempt to do neither: build a technically rigorous ML pipeline, evaluate it properly, and be transparent about the result — then use that result to teach something true about investing (diversification beats stock-picking) rather than to oversell a signal that isn't there.

---

## The ML story (the part I'm most proud of)

- **Leak-free model selection.** Every model (Ridge, Random Forest, Gradient Boosting, XGBoost) is selected via time-series cross-validation on the *training* data only — the held-out test set is never touched during selection. This fixed a real test-set leakage bug found mid-project.
- **Walk-forward backtesting**, not a single train/test split. A lone split gives one noisy estimate per stock; the backtest instead pools results across up to 5 sequential folds per stock, so "does this help" is judged on repeated evidence instead of one lucky (or unlucky) split.
- **The honest headline result:** across the walk-forward backtest, **8 of 30 stocks** showed the model beating a naive "no change" baseline. That's not a bug in the writeup — it's the finding. Daily OHLCV history alone does not give a reliable, consistent edge on next-day (or 5-day, or 20-day) price movement, and a handful of stocks beating baseline out of 30 is well within what you'd expect from noise alone, not evidence of a real edge.
- **What that result is used for:** rather than burying it, the app leans into it. The education layer built on top of this result makes the case, explicitly, for *why* this is evidence for diversification over stock-picking — turning a "negative" ML result into the actual teaching moment of the product.

If you're reviewing this project: ask about the 8/30 number. It's the most defensible, most interesting thing in here.

---

## Features

**Backend (FastAPI + PostgreSQL)**
- JWT auth (register/login, bcrypt password hashing, protected routes)
- Stock data endpoints: trending/top movers, sector filtering, peer comparison
- Personal watchlist (add/remove/list), protected by auth
- Multi-horizon forecasting (1d / 5d / 20d) with confidence bands derived from actual backtest residuals — not an assumed textbook interval
- Performance analytics: trailing returns (1W–1Y, YTD), rolling annualized volatility, 52-week range position
- Walk-forward backtest suite for both the price regressor and the direction classifier

**Frontend (Streamlit, native multipage)**
- Dashboard: candlestick + volume chart, live quick-access grid, normalized peer comparison, market movers
- Forecast page: fan chart showing the predicted path with a widening confidence band
- Performance page: return badges, volatility, 52-week range bar
- Watchlist page: add/remove stocks once logged in
- Embedded live TradingView chart + deep link per symbol
- Dark, glassmorphic UI with a consistent design system across pages

---

## Tech stack

`Python` · `FastAPI` · `PostgreSQL` · `SQLAlchemy` · `scikit-learn` · `XGBoost` · `pandas` / `numpy` · `Streamlit` · `Plotly` · `JWT (python-jose)` · `bcrypt (passlib)`

---

## Architecture

```
┌─────────────────────┐        ┌──────────────────────────┐
│   Streamlit (multi-  │  HTTP  │   FastAPI backend         │
│   page frontend)      │◄──────►│   /api/stocks, /auth,     │
│   Dashboard/Forecast/ │        │   /watchlist, /forecast   │
│   Performance/Watch-  │        │                           │
│   list/Learn           │        └─────────┬─────────────────┘
└─────────────────────┘                    │
                                             ▼
                                   ┌──────────────────┐
                                   │   PostgreSQL       │
                                   │   stocks, prices,   │
                                   │   users, watchlist  │
                                   └──────────────────┘
                                             ▲
                                             │
                                   ┌──────────────────┐
                                   │   ML pipeline       │
                                   │   train.py           │
                                   │   train_direction.py │
                                   │   train_forecast.py  │
                                   │   backtest.py         │
                                   └──────────────────┘
```

---

## Data

- 30 stocks tracked (India via NSE/BSE + global large-caps), sourced from Alpha Vantage and manually imported CSVs
- Handles Indian comma-grouped numbers and mixed date formats
- **Known cleanup item (in progress):** 10 companies are currently double-listed on both `.NS` and `.BSE`, which double-counts rather than adding genuine coverage since large-cap NSE/BSE prices track each other closely via arbitrage. Fix in progress: one exchange per company, giving 20 genuinely distinct names instead of 10 duplicated ones.

---

## Deliberate technical decisions (and why)

- **Dropped yfinance** for Alpha Vantage + manual CSVs, after hitting real rate-limit instability.
- **Dropped Prophet** for Ridge/RandomForest/GradientBoosting/XGBoost with explainable, CV-validated selection — Prophet's black-box confidence intervals and poor fit to individual stock series made it a worse fit than a small, well-regularized model zoo.
- **Confidence bands are backtest-derived, not assumed.** Rather than slap a textbook ±1.96σ on every forecast, the band width comes from each horizon's actual held-out residual distribution.

---

## Getting started

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# create a .env with DATABASE_URL and JWT_SECRET_KEY
uvicorn app.main:app --reload

# Train models (run once you have price history loaded)
python -m app.ml.train
python -m app.ml.train_direction
python -m app.ml.train_forecast
python -m app.ml.backtest

# Frontend
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

---

## Additional Task's

- [✅] Data cleanup: resolve the `.NS`/`.BSE` duplication (20 genuinely distinct Indian companies)
- [ ] Education layer: glossary, "how to start investing in India" primer, risk-profile quiz, and the diversification narrative tied explicitly to the 8/30 backtest result
- [ ] Full frontend rebuild in React + TailwindCSS (Binance-inspired)
- [ ] Dockerized deployment (Render/Railway backend, Vercel frontend)

---

## A note on what this project is (and isn't)

This is **not** a trading signal or investment advice tool, and nothing in it should be used to make real financial decisions. It's a demonstration of a properly validated ML pipeline applied to a domain (daily stock prices) where a naive viewer might expect an easy edge to exist — and a demonstration of what happens when you check for that edge rigorously instead of assuming it.
