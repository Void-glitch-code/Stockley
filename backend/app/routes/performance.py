"""
Performance panel endpoint: trailing returns over several horizons, rolling
volatility, and position within the 52-week range -- all derived from data
already in `historical_prices`, no new data sources needed.

Save as app/routes/performance.py.
Requires: pip install python-dateutil (usually already present via pandas,
but not guaranteed -- check before running).
"""
import numpy as np
import pandas as pd
from dateutil.relativedelta import relativedelta
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Stock, HistoricalPrice

router = APIRouter(prefix="/api/stocks", tags=["performance"])

# Horizon label -> how far back from the latest date to look, in CALENDAR
# time (not trading-day counts) -- "3 months ago" means 3 calendar months
# ago, then we snap to the closest trading day on or before that date.
RETURN_HORIZONS = {
    "1W": relativedelta(weeks=1),
    "1M": relativedelta(months=1),
    "3M": relativedelta(months=3),
    "6M": relativedelta(months=6),
    "1Y": relativedelta(years=1),
}


class ReturnPoint(BaseModel):
    pct_change: float | None
    as_of_date: str | None
    note: str | None = None


class VolatilityPoint(BaseModel):
    window_days: int
    annualized_pct: float | None
    note: str | None = None


class FiftyTwoWeekRange(BaseModel):
    low: float
    high: float
    current: float
    position_pct: float  # 0 = at 52w low, 100 = at 52w high


class PerformanceResponse(BaseModel):
    symbol: str
    as_of_date: str
    returns: dict[str, ReturnPoint]
    volatility: dict[str, VolatilityPoint]
    fifty_two_week: FiftyTwoWeekRange | None


def load_price_history(db: Session, stock_id: int) -> pd.DataFrame:
    rows = (
        db.query(HistoricalPrice)
        .filter(HistoricalPrice.stock_id == stock_id)
        .order_by(HistoricalPrice.date)
        .all()
    )
    return pd.DataFrame([{"date": r.date, "close": r.close} for r in rows])


def price_on_or_before(df: pd.DataFrame, target_date):
    """Latest close on or before target_date, or None if no such row exists
    (e.g. target_date predates the stock's earliest recorded price)."""
    eligible = df[df["date"] <= target_date]
    if eligible.empty:
        return None
    row = eligible.iloc[-1]
    return float(row["close"]), row["date"]


def compute_returns(df: pd.DataFrame, last_date, last_close: float) -> dict:
    results = {}
    earliest_available = df["date"].min()

    for label, offset in RETURN_HORIZONS.items():
        target_date = last_date - offset
        if target_date < earliest_available:
            results[label] = ReturnPoint(
                pct_change=None, as_of_date=None,
                note=f"Not enough history ({(last_date - earliest_available).days} days available)",
            )
            continue

        found = price_on_or_before(df, target_date)
        if found is None:
            results[label] = ReturnPoint(pct_change=None, as_of_date=None, note="No matching price found")
            continue

        past_close, matched_date = found
        pct_change = (last_close - past_close) / past_close * 100
        results[label] = ReturnPoint(pct_change=round(pct_change, 2), as_of_date=str(matched_date)[:10])

    # YTD is calendar-anchored to Jan 1, not a fixed lookback window
    jan_1 = last_date.replace(month=1, day=1)
    if jan_1 < earliest_available:
        results["YTD"] = ReturnPoint(pct_change=None, as_of_date=None, note="Not enough history for YTD")
    else:
        found = price_on_or_before(df, jan_1)
        if found is None:
            results["YTD"] = ReturnPoint(pct_change=None, as_of_date=None, note="No matching price found")
        else:
            past_close, matched_date = found
            pct_change = (last_close - past_close) / past_close * 100
            results["YTD"] = ReturnPoint(pct_change=round(pct_change, 2), as_of_date=str(matched_date)[:10])

    return results


def compute_volatility(df: pd.DataFrame) -> dict:
    """Annualized rolling volatility over the trailing 21 (~1M) and 63 (~3M)
    trading days: std(daily % returns) * sqrt(252)."""
    daily_returns = df["close"].pct_change().dropna()
    results = {}
    for window_label, window_days in [("1M", 21), ("3M", 63)]:
        if len(daily_returns) < window_days:
            results[window_label] = VolatilityPoint(
                window_days=window_days, annualized_pct=None,
                note=f"Not enough history ({len(daily_returns)} daily returns available)",
            )
            continue
        recent = daily_returns.tail(window_days)
        annualized_pct = float(recent.std() * np.sqrt(252) * 100)
        results[window_label] = VolatilityPoint(window_days=window_days, annualized_pct=round(annualized_pct, 2))
    return results


def compute_52_week_range(df: pd.DataFrame, last_close: float):
    window = df.tail(252)  # ~1 trading year; uses whatever's available if less
    if len(window) < 5:
        return None
    low = float(window["close"].min())
    high = float(window["close"].max())
    position_pct = 50.0 if high == low else (last_close - low) / (high - low) * 100
    return FiftyTwoWeekRange(low=low, high=high, current=last_close, position_pct=round(position_pct, 1))


@router.get("/{symbol}/performance", response_model=PerformanceResponse)
def get_performance(symbol: str, db: Session = Depends(get_db)):
    stock = db.query(Stock).filter(Stock.symbol == symbol).first()
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' not found")

    df = load_price_history(db, stock.id)
    if df.empty:
        raise HTTPException(status_code=404, detail=f"No price history for '{symbol}'")

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    last_row = df.iloc[-1]
    last_date = last_row["date"]
    last_close = float(last_row["close"])

    return PerformanceResponse(
        symbol=symbol,
        as_of_date=str(last_date)[:10],
        returns=compute_returns(df, last_date, last_close),
        volatility=compute_volatility(df),
        fifty_two_week=compute_52_week_range(df, last_close),
    )