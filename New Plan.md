# Stockley — Production Roadmap

> **Current Status:** Beta Backend Complete ✅
>
> Stockley is an educational stock market analytics platform focused on helping beginners understand market behavior rather than recommending investments. The backend, machine learning pipeline, and APIs are feature complete for the beta release. The remaining work focuses on production hardening, authentication improvements, frontend redesign, and deployment.

---

# Current Project Structure

```text
backend/
│
├── app/
│   ├── authentication/
│   │
│   ├── ml/
│   │   ├── saved_models/
│   │   ├── saved_models_direction/
│   │   ├── saved_models_forecast/
│   │   ├── __init__.py
│   │   ├── backtest.py
│   │   ├── features.py
│   │   ├── train.py
│   │   ├── train_direction.py
│   │   └── train_forecast.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── forecast.py
│   │   ├── market.py
│   │   ├── performance.py
│   │   ├── predict.py
│   │   ├── stocks.py
│   │   └── watchlist.py
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── data_fetcher.py
│   │   ├── import_manual_csv.py
│   │   └── import_nse_csv.py
│   │
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── schemas_auth.py
│   └── security.py
│
├── data_import/
│   ├── global/
│   └── nse/
│
├── .env
├── .env.example
├── init_db.py
├── NOTES.txt
└── requirements.txt
```

---

# Beta Features Completed ✅

## Authentication

- OAuth2 Password Flow
- JWT Authentication
- Password hashing (bcrypt)
- Protected routes
- User accounts
- Watchlist authentication

---

## Backend APIs

### Stocks

- Stock lookup
- Historical prices
- Company information
- Stock comparison
- Sector filtering
- Market overview
- Trending stocks

### Predictions

- Price prediction
- Direction prediction
- Forecast endpoint
- Performance metrics

### User

- Authentication
- Watchlist CRUD

---

## Machine Learning

### Models

- Ridge Regression
- Random Forest
- Gradient Boosting

### Pipeline

- Feature engineering
- Model selection using cross validation
- Leak-free training pipeline
- Walk-forward validation
- Backtesting
- Forecast training
- Direction classification

---

## Database

- PostgreSQL
- SQLAlchemy ORM
- Historical stock prices
- User management
- Watchlists

---

## Data Pipeline

Current Sources

- Alpha Vantage API
- Manual CSV imports
- NSE historical CSVs
- Global stock CSVs

Features

- Automatic historical imports
- Mixed date parsing
- Indian number formatting support
- Database ingestion pipeline

---

# Current Results

- 30 stocks tracked
- PostgreSQL-backed storage
- Leak-free ML pipeline
- Honest backtesting
- Forecasting support
- Direction classification
- REST API architecture
- OAuth2 + JWT security

---

# Remaining Work (Production)

## Phase 1 — Improve Data Layer

Current

```
Alpha Vantage
      +
Manual CSV
```

Target

```
              Finnhub
                 │
                 │
      Alpha Vantage
                 │
                 │
         Manual CSV Imports
                 │
                 ▼
      Unified Data Provider Layer
                 │
                 ▼
          PostgreSQL Database
                 │
                 ▼
      Feature Engineering Pipeline
                 │
                 ▼
          Machine Learning Models
```

### Tasks

- Add Finnhub integration
- Create provider abstraction
- Automatic provider fallback
- Scheduled daily updates
- Automatic data validation
- Retrain models using larger historical datasets

---

## Phase 2 — Data Cleanup

Current issue

Several Indian companies are duplicated using both NSE and BSE listings.

Example

```
TCS.NS
TCS.BSE
```

These represent the same company and add little additional information.

### Tasks

- Remove duplicated exchange listings
- Keep one listing per company
- Maintain approximately 30 unique stocks
- Delete duplicate historical records
- Retrain affected models

---

## Phase 3 — Authentication Upgrade

Current

- OAuth2
- JWT

Target

- OAuth2
- JWT
- Google Sign-In
- Two-Factor Authentication

---

### Google OAuth

Tasks

- Create Google Cloud project
- Configure OAuth Consent Screen
- Generate Client ID
- Add Google OAuth endpoint
- Verify Google ID Token
- Create users automatically
- Issue JWT after successful verification

Authentication Flow

```
User

↓

Google Login

↓

Google Authentication

↓

Backend verifies ID Token

↓

Create/Get User

↓

Issue JWT

↓

Authenticated
```

---

### Two-Factor Authentication (TOTP)

Recommended libraries

- pyotp
- qrcode

Database additions

```
two_factor_enabled

two_factor_secret
```

Authentication Flow

```
Username

↓

Password

↓

6-digit Authenticator Code

↓

JWT

↓

Access Granted
```

Supported apps

- Google Authenticator
- Microsoft Authenticator
- Authy

---

## Phase 4 — Backend Improvements

### Scheduler

Automatic daily jobs

- Fetch latest stock prices
- Update PostgreSQL
- Generate indicators
- Retrain models (scheduled)
- Save latest models

---

### Logging

- Request logging
- Error logging
- Model logs
- Training logs

---

### API Improvements

- Response caching
- Better exception handling
- Rate limiting
- Health endpoint
- Metrics endpoint

---

### Data Layer Refactor

Replace

```
utils/data_fetcher.py
```

With

```
utils/

fetchers/

├── alpha.py
├── finnhub.py
├── csv_loader.py
└── __init__.py
```

This separates providers cleanly and makes future integrations much easier.

---

# Frontend (Deferred)

Frontend is intentionally postponed until backend reaches production quality.

Planned stack

- React
- TailwindCSS
- Binance-inspired UI
- Responsive design
- Better charting
- Cleaner dashboard
- Improved watchlists

---

# Deployment

## Docker

Create

- Dockerfile
- docker-compose.yml
- Production environment variables

---

## Backend

Deploy to

- Railway
- Render

---

## Database

Deploy PostgreSQL using

- Neon
- Supabase

---

## Frontend

Deploy React application using

- Vercel

---

# Stretch Goals

These are outside Version 1.0.

## Backend

- Redis caching
- Celery workers
- Background retraining
- Refresh tokens
- Email verification
- Password reset
- API analytics

---

## Machine Learning

- Model versioning
- SHAP explainability
- Confidence calibration
- Better forecasting models
- News sentiment analysis

---

## DevOps

- GitHub Actions
- Automated testing
- CI/CD pipeline
- Monitoring
- Automated Docker builds

---

# Completed Highlights

- PostgreSQL backend
- FastAPI REST API
- OAuth2 Authentication
- JWT Security
- Watchlists
- Stock comparison
- Trending stocks
- Forecasting
- Performance metrics
- Regression models
- Direction classifier
- Leak-free cross-validation
- Walk-forward backtesting
- Honest evaluation methodology
- Historical data pipeline
- Streamlit beta dashboard

---

# Version Timeline

## ✅ Beta (Completed)

- Backend APIs
- Authentication
- Database
- Machine Learning
- Data pipeline
- Streamlit dashboard

---

## 🚧 Version 1.0

- Finnhub integration
- Google OAuth
- Two-Factor Authentication
- Provider abstraction
- Docker
- Deployment
- React frontend

---

## 🚀 Future Versions

- Portfolio analytics
- Sentiment analysis
- Explainable AI
- Advanced forecasting
- CI/CD
- Monitoring