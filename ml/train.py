"""
PayShield AI - Model Training Pipeline
Trains 3 lightweight models: Isolation Forest, XGBoost, Logistic Regression.
"""

import numpy as np
import joblib
import os
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(SCRIPT_DIR, "..", "backend", "models")


def load_data():
    """Load preprocessed train/test data."""
    data_path = os.path.join(MODELS_DIR, "train_test_data.pkl")
    X_train, X_test, y_train, y_test = joblib.load(data_path)
    print(f"Loaded data: Train={len(X_train)}, Test={len(X_test)}")
    return X_train, X_test, y_train, y_test


def train_isolation_forest(X_train, y_train):
    """Train Isolation Forest for unsupervised anomaly detection."""
    print("\n[1/3] Training Isolation Forest...")
    model = IsolationForest(
        n_estimators=100,
        contamination=0.1,
        max_samples='auto',
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train)

    model_path = os.path.join(MODELS_DIR, "isolation_forest.pkl")
    joblib.dump(model, model_path)
    print(f"  → Saved to {model_path}")
    return model


def train_xgboost(X_train, y_train):
    """Train XGBoost classifier for fraud detection."""
    print("\n[2/3] Training XGBoost...")

    # Handle class imbalance with scale_pos_weight
    n_neg = np.sum(y_train == 0)
    n_pos = np.sum(y_train == 1)
    scale_pos = n_neg / n_pos if n_pos > 0 else 1

    model = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        scale_pos_weight=scale_pos,
        use_label_encoder=False,
        eval_metric='logloss',
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    model_path = os.path.join(MODELS_DIR, "xgboost.pkl")
    joblib.dump(model, model_path)
    print(f"  → Saved to {model_path}")
    return model


def train_logistic_regression(X_train, y_train):
    """Train Logistic Regression as interpretable baseline."""
    print("\n[3/3] Training Logistic Regression...")
    model = LogisticRegression(
        class_weight='balanced',
        max_iter=1000,
        random_state=42,
        C=1.0,
    )
    model.fit(X_train, y_train)

    model_path = os.path.join(MODELS_DIR, "logistic_regression.pkl")
    joblib.dump(model, model_path)
    print(f"  → Saved to {model_path}")
    return model


def main():
    print("=" * 60)
    print("PayShield AI - Model Training")
    print("=" * 60)

    X_train, X_test, y_train, y_test = load_data()

    # Train all 3 models
    iso_model = train_isolation_forest(X_train, y_train)
    xgb_model = train_xgboost(X_train, y_train)
    lr_model = train_logistic_regression(X_train, y_train)

    print(f"\n{'=' * 60}")
    print("All 3 models trained and saved successfully!")
    print(f"Models directory: {MODELS_DIR}")
    print(f"  - isolation_forest.pkl")
    print(f"  - xgboost.pkl")
    print(f"  - logistic_regression.pkl")
    print(f"  - scaler.pkl")
    print(f"  - feature_columns.pkl")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
