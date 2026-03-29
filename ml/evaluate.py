"""
PayShield AI - Model Evaluation
Computes accuracy, precision, recall, F1, ROC-AUC for all models.
"""

import numpy as np
import joblib
import os
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix,
)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(SCRIPT_DIR, "..", "backend", "models")


def evaluate_model(name, y_true, y_pred, y_prob=None):
    """Print comprehensive metrics for a model."""
    print(f"\n{'─' * 50}")
    print(f"  {name}")
    print(f"{'─' * 50}")

    print(f"  Accuracy:  {accuracy_score(y_true, y_pred):.4f}")
    print(f"  Precision: {precision_score(y_true, y_pred, zero_division=0):.4f}")
    print(f"  Recall:    {recall_score(y_true, y_pred, zero_division=0):.4f}")
    print(f"  F1 Score:  {f1_score(y_true, y_pred, zero_division=0):.4f}")

    if y_prob is not None:
        auc = roc_auc_score(y_true, y_prob)
        print(f"  ROC-AUC:   {auc:.4f}")

    cm = confusion_matrix(y_true, y_pred)
    print(f"\n  Confusion Matrix:")
    print(f"    TN={cm[0][0]:5d}  FP={cm[0][1]:5d}")
    print(f"    FN={cm[1][0]:5d}  TP={cm[1][1]:5d}")


def main():
    print("=" * 60)
    print("PayShield AI - Model Evaluation")
    print("=" * 60)

    # Load test data
    X_train, X_test, y_train, y_test = joblib.load(os.path.join(MODELS_DIR, "train_test_data.pkl"))
    print(f"Test set: {len(X_test)} samples ({np.sum(y_test)} fraud)")

    # --- Isolation Forest ---
    iso_model = joblib.load(os.path.join(MODELS_DIR, "isolation_forest.pkl"))
    iso_raw = iso_model.predict(X_test)
    iso_pred = np.where(iso_raw == -1, 1, 0)  # -1 = anomaly = fraud
    iso_scores = -iso_model.score_samples(X_test)  # Higher = more anomalous
    iso_prob = (iso_scores - iso_scores.min()) / (iso_scores.max() - iso_scores.min())
    evaluate_model("Isolation Forest", y_test, iso_pred, iso_prob)

    # --- XGBoost ---
    xgb_model = joblib.load(os.path.join(MODELS_DIR, "xgboost.pkl"))
    xgb_pred = xgb_model.predict(X_test)
    xgb_prob = xgb_model.predict_proba(X_test)[:, 1]
    evaluate_model("XGBoost", y_test, xgb_pred, xgb_prob)

    # --- Logistic Regression ---
    lr_model = joblib.load(os.path.join(MODELS_DIR, "logistic_regression.pkl"))
    lr_pred = lr_model.predict(X_test)
    lr_prob = lr_model.predict_proba(X_test)[:, 1]
    evaluate_model("Logistic Regression", y_test, lr_pred, lr_prob)

    # --- Ensemble ---
    print(f"\n{'=' * 60}")
    print("  ENSEMBLE (0.5*XGB + 0.3*IF + 0.2*LR)")
    print(f"{'=' * 60}")
    ensemble_prob = 0.5 * xgb_prob + 0.3 * iso_prob + 0.2 * lr_prob
    ensemble_pred = (ensemble_prob >= 0.5).astype(int)
    evaluate_model("Ensemble", y_test, ensemble_pred, ensemble_prob)

    print(f"\n{'=' * 60}")
    print("Evaluation complete!")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
