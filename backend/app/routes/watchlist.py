"""
Watchlist endpoints, all protected by get_current_user (Bearer JWT).
Save as app/routes/watchlist.py.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Stock, User, Watchlist
from app.security import get_current_user

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


class WatchlistAdd(BaseModel):
    symbol: str


class WatchlistItem(BaseModel):
    symbol: str
    name: str | None
    sector: str | None
    last_price: float | None
    added_at: str


@router.post("", response_model=WatchlistItem, status_code=status.HTTP_201_CREATED)
def add_to_watchlist(
    payload: WatchlistAdd,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stock = db.query(Stock).filter(Stock.symbol == payload.symbol).first()
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock '{payload.symbol}' not found")

    existing = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == current_user.id, Watchlist.stock_id == stock.id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail=f"'{payload.symbol}' is already in your watchlist")

    entry = Watchlist(user_id=current_user.id, stock_id=stock.id)
    db.add(entry)
    db.commit()
    db.refresh(entry)

    return WatchlistItem(
        symbol=stock.symbol, name=stock.name, sector=stock.sector,
        last_price=stock.last_price, added_at=str(entry.added_at),
    )


@router.get("", response_model=list[WatchlistItem])
def get_watchlist(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    entries = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == current_user.id)
        .order_by(Watchlist.added_at.desc())
        .all()
    )
    return [
        WatchlistItem(
            symbol=e.stock.symbol, name=e.stock.name, sector=e.stock.sector,
            last_price=e.stock.last_price, added_at=str(e.added_at),
        )
        for e in entries
    ]


@router.delete("/{symbol}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_watchlist(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stock = db.query(Stock).filter(Stock.symbol == symbol).first()
    if not stock:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol}' not found")

    entry = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == current_user.id, Watchlist.stock_id == stock.id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail=f"'{symbol}' is not in your watchlist")

    db.delete(entry)
    db.commit()
    return None
