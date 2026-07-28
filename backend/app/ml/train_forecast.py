"""
Multi-horizon extension of train.py: trains separate regression models for
5-day and 20-day ahead price targets, in addition to the existing next-day
model. Reuses the exact same feature set, candidate models, and leak-free
CV selection logic as train.py (imported directly) -- only the horizon
(and therefore the target column) changes.

Also records the residual distribution on the held-out test set for each
(stock, horizon) pair. This is used at serving time to build an honest
confidence band around the forecast path, rather than an assumed textbook
+/-1.96 sigma interval.

Usage: python -m app.ml.train_forecast
"""
import os
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.metrics import mean_absolute_error, mean_squared_error

from app.database import SessionLocal
from app.models import Stock, HistoricalPrice
from app.ml.features import build_features
from app.ml.train import (
    CANDIDATE_MODELS,
    select_best_model_and_alpha,
    TEST_SIZE_FRACTION,
    MIN_ROWS_REQUIRED,
)

MODELS_DIR = os.path.join(os.path.dirname(__file__), "saved_models_forecast")

# Trading days ahead. 1 duplicates train.py's existing model but keeps every
# horizon's artifact under one roof so the forecast endpoint only has to
# look in one place.
HORIZONS = [1, 5, 20]


def load_price_history(db, stock_id: int) -> pd.DataFrame:
    rows = (
        db.query(HistoricalPrice)
        .filter(HistoricalPrice.stock_id == stock_id)
        .order_by(HistoricalPrice.date)
        .all()
    )
    return pd.DataFrame([{
        "date": r.date, "open": r.open, "high": r.high,
        "low": r.low, "close": r.close, "volume": r.volume,
    } for r in rows])


def add_horizon_target(features_df: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """
    Overwrites the (next-day) target/target_return columns that build_features
    produced with horizon-days-ahead versions instead. Shifting is done in
    ROW terms -- i.e. `horizon` TRADING days ahead, not calendar days -- which
    is consistent with how build_features already defines its 1-day target.
    """
    df = features_df.copy()
    df["target"] = df["close"].shift(-horizon)
    df["target_return"] = (df["target"] - df["close"]) / df["close"]
    return df.dropna(subset=["target"]).reset_index(drop=True)


def train_one_stock_horizon(symbol: str, base_features_df: pd.DataFrame,
                             feature_cols: list, horizon: int) -> dict | None:
    features_df = add_horizon_target(base_features_df, horizon)

    if len(features_df) < MIN_ROWS_REQUIRED:
        print(f"  [{symbol} h={horizon}] Skipping: only {len(features_df)} usable rows.")
        return None

    split_idx = int(len(features_df) * (1 - TEST_SIZE_FRACTION))
    train_df = features_df.iloc[:split_idx]
    test_df = features_df.iloc[split_idx:]

    if len(train_df) < MIN_ROWS_REQUIRED or len(test_df) < 3:
        print(f"  [{symbol} h={horizon}] Skipping: not enough rows after split "
              f"(train={len(train_df)}, test={len(test_df)}).")
        return None

    X_train, y_train = train_df[feature_cols], train_df["target_return"]
    X_test = test_df[feature_cols]
    y_test_price = test_df["target"]

    # Naive baseline for this horizon: "price in `horizon` days = today's price"
    naive_preds = test_df["close"].values
    naive_mae = mean_absolute_error(y_test_price, naive_preds)

    best_name, best_alpha, cv_scores = select_best_model_and_alpha(train_df, feature_cols)

    model = CANDIDATE_MODELS[best_name]()
    model.fit(X_train, y_train)

    predicted_returns = model.predict(X_test)
    shrunk_returns = best_alpha * predicted_returns
    predicted_prices = test_df["close"].values * (1 + shrunk_returns)

    mae = mean_absolute_error(y_test_price, predicted_prices)
    rmse = np.sqrt(mean_squared_error(y_test_price, predicted_prices))

    # Residuals as a PERCENTAGE of price -- lets us translate this horizon's
    # historical test-set error into a +/- band around any future predicted
    # price, regardless of that stock's price level.
    pct_residuals = (predicted_prices - y_test_price.values) / y_test_price.values
    residual_std_pct = float(np.std(pct_residuals))
    residual_mae_pct = float(np.mean(np.abs(pct_residuals)))

    os.makedirs(MODELS_DIR, exist_ok=True)
    model_path = os.path.join(MODELS_DIR, f"{symbol}_h{horizon}.joblib")
    joblib.dump({
        "model": model,
        "feature_cols": feature_cols,
        "horizon": horizon,
        "model_name": best_name,
        "shrinkage_alpha": best_alpha,
        "residual_std_pct": residual_std_pct,
        "residual_mae_pct": residual_mae_pct,
        "trained_at": datetime.utcnow().isoformat(),
        "last_data_date": str(base_features_df["date"].max()),
    }, model_path)

    beats_baseline = mae < naive_mae
    print(f"  [{symbol} h={horizon}] {best_name} (alpha={best_alpha}) | "
          f"MAE={mae:.2f} vs baseline={naive_mae:.2f} "
          f"({'BEATS' if beats_baseline else 'does NOT beat'}) | "
          f"residual std={residual_std_pct * 100:.2f}%")

    return {
        "symbol": symbol, "horizon": horizon, "model_name": best_name,
        "mae": mae, "rmse": rmse, "naive_mae": naive_mae, "beats_baseline": beats_baseline,
        "residual_std_pct": residual_std_pct, "residual_mae_pct": residual_mae_pct,
        "train_rows": len(train_df), "test_rows": len(test_df),
    }


def main():
    db = SessionLocal()
    results = []
    try:
        stocks = db.query(Stock).order_by(Stock.symbol).all()
        print(f"Training multi-horizon forecast models for {len(stocks)} stocks "
              f"across horizons {HORIZONS}...\n")

        for stock in stocks:
            raw_df = load_price_history(db, stock.id)
            if raw_df.empty:
                print(f"Skipping {stock.symbol}: no price history in DB.")
                continue

            base_features_df, feature_cols = build_features(raw_df)
            print(f"Processing {stock.symbol}...")

            for horizon in HORIZONS:
                result = train_one_stock_horizon(stock.symbol, base_features_df, feature_cols, horizon)
                if result:
                    results.append(result)
    finally:
        db.close()

    print("\n--- Summary ---")
    if results:
        summary_df = pd.DataFrame(results)
        for horizon in HORIZONS:
            h_df = summary_df[summary_df["horizon"] == horizon]
            if h_df.empty:
                continue
            n_beats = h_df["beats_baseline"].sum()
            avg_residual = h_df["residual_std_pct"].mean() * 100
            print(f"Horizon={horizon}d: {n_beats}/{len(h_df)} stocks beat baseline | "
                  f"avg residual std={avg_residual:.2f}%")
    else:
        print("No models were trained -- check you have enough price history per stock.")


if __name__ == "__main__":
    main()