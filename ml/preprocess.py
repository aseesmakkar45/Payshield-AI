"""
PayShield AI - Data Preprocessing Pipeline
Cleans, normalizes, and extracts features from synthetic transaction data.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, "datasets", "synthetic_data.csv")
MODELS_DIR = os.path.join(SCRIPT_DIR, "..", "backend", "models")


def load_data():
    """Load raw synthetic data."""
    df = pd.read_csv(DATA_PATH)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    print(f"Loaded {len(df)} transactions ({df['is_fraud'].sum()} fraud)")
    return df


def engineer_features(df):
    """Transform raw transactions into ML-ready features."""

    # Time-based features
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["is_odd_hour"] = df["hour"].apply(lambda h: 1 if 1 <= h <= 4 else 0)

    # Per-user statistics (computed on full dataset for profile simulation)
    user_stats = df.groupby("user_id")["amount"].agg(["mean", "std", "count"]).reset_index()
    user_stats.columns = ["user_id", "user_avg_amount", "user_std_amount", "user_tx_count"]
    user_stats["user_std_amount"] = user_stats["user_std_amount"].fillna(1)
    df = df.merge(user_stats, on="user_id", how="left")

    # Amount deviation ratio (z-score)
    df["amount_deviation_ratio"] = (df["amount"] - df["user_avg_amount"]) / df["user_std_amount"]

    # New receiver flag
    user_receiver_counts = df.groupby(["user_id", "receiver_id"]).size().reset_index(name="pair_count")
    df = df.merge(user_receiver_counts, on=["user_id", "receiver_id"], how="left")
    df["is_new_receiver"] = (df["pair_count"] <= 1).astype(int)

    # Transaction velocity (count of txns by same user within same hour - simplified)
    df["hour_key"] = df["timestamp"].dt.strftime("%Y-%m-%d-%H")
    velocity = df.groupby(["user_id", "hour_key"]).size().reset_index(name="tx_velocity")
    df = df.merge(velocity, on=["user_id", "hour_key"], how="left")

    # Amount log (for scale normalization)
    df["amount_log"] = np.log1p(df["amount"])

    # High amount flag
    df["is_high_amount"] = (df["amount"] > 10000).astype(int)

    print(f"Engineered {len(df.columns)} features")
    return df


def prepare_ml_data(df):
    """Prepare feature matrix and labels for ML training."""

    feature_cols = [
        "amount_log",
        "amount_deviation_ratio",
        "hour",
        "day_of_week",
        "is_weekend",
        "is_odd_hour",
        "is_new_receiver",
        "tx_velocity",
        "is_high_amount",
        "user_avg_amount",
        "user_std_amount",
        "user_tx_count",
    ]

    X = df[feature_cols].fillna(0)
    y = df["is_fraud"]

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Scale
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Save scaler
    os.makedirs(MODELS_DIR, exist_ok=True)
    scaler_path = os.path.join(MODELS_DIR, "scaler.pkl")
    joblib.dump(scaler, scaler_path)
    print(f"Scaler saved to {scaler_path}")

    # Save feature column names
    feature_path = os.path.join(MODELS_DIR, "feature_columns.pkl")
    joblib.dump(feature_cols, feature_path)
    print(f"Feature columns saved to {feature_path}")

    print(f"\nDataset split:")
    print(f"  Train: {len(X_train)} samples ({y_train.sum()} fraud, {y_train.mean()*100:.1f}%)")
    print(f"  Test:  {len(X_test)} samples ({y_test.sum()} fraud, {y_test.mean()*100:.1f}%)")

    return X_train_scaled, X_test_scaled, y_train, y_test, feature_cols


def main():
    print("=" * 60)
    print("PayShield AI - Data Preprocessing")
    print("=" * 60)

    df = load_data()
    df = engineer_features(df)
    X_train, X_test, y_train, y_test, feature_cols = prepare_ml_data(df)

    # Save processed splits for training
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump((X_train, X_test, y_train.values, y_test.values), os.path.join(MODELS_DIR, "train_test_data.pkl"))
    print(f"\nProcessed data saved to {MODELS_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
