import pandas as pd
import numpy as np


LAG_DAYS = [1, 2, 3, 5, 10]
ROLLING_WINDOWS = [5, 10, 20]


def _compute_feature_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    
    df = df.copy().sort_values("date").reset_index(drop=True)

    for lag in LAG_DAYS:
        df[f"close_lag_{lag}"] = df["close"].shift(lag)

    for window in ROLLING_WINDOWS:
        df[f"close_roll_mean_{window}"] = df["close"].shift(1).rolling(window).mean()
        df[f"close_roll_std_{window}"] = df["close"].shift(1).rolling(window).std()

    df["daily_return"] = df["close"].pct_change()
    df["momentum_5"] = df["close"].shift(1) - df["close"].shift(6)
    df["volume_roll_mean_5"] = df["volume"].shift(1).rolling(5).mean()
    df["high_low_spread"] = (df["high"] - df["low"]) / df["close"]

    feature_cols = (
        [f"close_lag_{lag}" for lag in LAG_DAYS]
        + [f"close_roll_mean_{w}" for w in ROLLING_WINDOWS]
        + [f"close_roll_std_{w}" for w in ROLLING_WINDOWS]
        + ["daily_return", "momentum_5", "volume_roll_mean_5", "high_low_spread"]
    )
    return df, feature_cols


def build_features(df: pd.DataFrame) -> pd.DataFrame:
        
    df, feature_cols = _compute_feature_columns(df)

    # --- Target: next day's close (kept for reference/evaluation) ---
    df["target"] = df["close"].shift(-1)

    df["target_return"] = (df["close"].shift(-1) / df["close"]) - 1

    result = df[["date", "close"] + feature_cols + ["target", "target_return"]].dropna().reset_index(drop=True)
    return result, feature_cols


def build_latest_features(df: pd.DataFrame) -> pd.Series | None:
   
    df, feature_cols = _compute_feature_columns(df)
    latest_row = df.iloc[-1]

    if latest_row[feature_cols].isna().any():
        return None  # not enough history to compute all rolling/lag features

    return latest_row[["date", "close"] + feature_cols]


if __name__ == "__main__":
    
    dates = pd.date_range("2026-01-01", periods=40, freq="B")
    fake = pd.DataFrame({
        "date": dates,
        "open": np.linspace(100, 140, 40) + np.random.randn(40),
        "high": np.linspace(101, 141, 40) + np.random.randn(40),
        "low": np.linspace(99, 139, 40) + np.random.randn(40),
        "close": np.linspace(100, 140, 40) + np.random.randn(40),
        "volume": np.random.randint(100000, 500000, 40),
    })
    features, cols = build_features(fake)
    print(f"Feature columns: {cols}")
    print(f"Resulting shape: {features.shape}")
    print(features.head())