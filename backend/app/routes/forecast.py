"""
Forecast endpoint: given a symbol, returns a multi-horizon predicted price
path (1d, 5d, 20d by default) plus a confidence band derived from each
horizon model's historical test-set residuals -- built for the frontend
fan chart.

Save as app/routes/forecast.py.
"""
import os
import joblib
import pandas as pd
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Stock, HistoricalPrice
from app.ml.features import build_features
from app.ml.train_forecast import MODELS_DIR, HORIZONS

router = APIRouter(prefix="/api/stocks", tags=["forecast"])

# ~90% band. Swap to 1.96 for a ~95% band if you'd rather match convention,
# though 90% is arguably more honest given how few test rows some stocks have.
Z_SCORE = 1.645


class ForecastPoint(BaseModel):
    horizon_days: int
    predicted_price: float
    lower_bound: float
    upper_bound: float


class ForecastResponse(BaseModel):
    symbol: str
    last_close: float
    last_date: str
    points: list[ForecastPoint]


def load_price_history(db: Session, stock_id: int):
    return (
        db.query(HistoricalPrice)
        .filter(HistoricalPrice.stock_id == stock_id)
        .order_by(HistoricalPrice.date)
        .all()
    )


@router.get("/{symbol}/forecast", response_model=ForecastResponse)
def get_forecast(symbol: str, db: Session = Depends(get_db)):
    stock = db.query(Stock).filter(Stock.symbol == symbol).first()
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' not found")

    price_rows = load_price_history(db, stock.id)
    if not price_rows:
        raise HTTPException(status_code=404, detail=f"No price history for '{symbol}'")

    raw_df = pd.DataFrame([{
        "date": r.date, "open": r.open, "high": r.high,
        "low": r.low, "close": r.close, "volume": r.volume,
    } for r in price_rows])

    features_df, _ = build_features(raw_df)
    if features_df.empty:
        raise HTTPException(status_code=422, detail=f"Not enough data to forecast '{symbol}'")

    latest_row = features_df.iloc[[-1]]  # most recent row -> input for every horizon
    last_close = float(latest_row["close"].values[0])
    last_date = str(latest_row["date"].values[0])[:10]

    points = []
    for horizon in HORIZONS:
        model_path = os.path.join(MODELS_DIR, f"{symbol}_h{horizon}.joblib")
        if not os.path.exists(model_path):
            continue  # skip horizons that weren't trained (e.g. too little data for that stock)

        bundle = joblib.load(model_path)
        model = bundle["model"]
        alpha = bundle["shrinkage_alpha"]
        residual_std_pct = bundle["residual_std_pct"]

        X_latest = latest_row[bundle["feature_cols"]]
        predicted_return = model.predict(X_latest)[0]
        shrunk_return = alpha * predicted_return
        predicted_price = last_close * (1 + shrunk_return)

        band_width = predicted_price * residual_std_pct * Z_SCORE
        points.append(ForecastPoint(
            horizon_days=horizon,
            predicted_price=round(predicted_price, 2),
            lower_bound=round(predicted_price - band_width, 2),
            upper_bound=round(predicted_price + band_width, 2),
        ))

    if not points:
        raise HTTPException(
            status_code=422,
            detail=f"No trained forecast models found for '{symbol}'. Run `python -m app.ml.train_forecast` first.",
        )

    return ForecastResponse(symbol=symbol, last_close=last_close, last_date=last_date, points=points)