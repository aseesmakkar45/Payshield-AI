"""
PayShield AI - ML Engine
Multi-model ensemble inference with in-memory model loading.
Models: Isolation Forest, XGBoost, Logistic Regression
"""

import numpy as np
import joblib
import os
from typing import Optional

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")

# In-memory model storage (loaded once at startup)
_models = {
    "isolation_forest": None,
    "xgboost": None,
    "logistic_regression": None,
    "scaler": None,
}
_models_loaded = False


def load_models():
    """Load all models into memory. Called once at startup."""
    global _models_loaded

    try:
        _models["isolation_forest"] = joblib.load(os.path.join(MODELS_DIR, "isolation_forest.pkl"))
        _models["xgboost"] = joblib.load(os.path.join(MODELS_DIR, "xgboost.pkl"))
        _models["logistic_regression"] = joblib.load(os.path.join(MODELS_DIR, "logistic_regression.pkl"))
        _models["scaler"] = joblib.load(os.path.join(MODELS_DIR, "scaler.pkl"))
        _models_loaded = True
        print("[ML Engine] All 3 models loaded into memory")
    except FileNotFoundError as e:
        print(f"[ML Engine] Warning: Model file not found: {e}")
        print("[ML Engine] Running in fallback mode (heuristic scoring)")
        _models_loaded = False


def predict_isolation_forest(features_scaled: np.ndarray) -> float:
    """Get anomaly score from Isolation Forest (0-1, higher = more anomalous)."""
    model = _models.get("isolation_forest")
    if model is None:
        return 0.5

    raw_score = -model.score_samples(features_scaled)[0]
    # Normalize to 0-1 range (typical range is -0.5 to 0.5)
    normalized = min(1.0, max(0.0, (raw_score + 0.5)))
    return float(normalized)


def predict_xgboost(features_scaled: np.ndarray) -> float:
    """Get fraud probability from XGBoost."""
    model = _models.get("xgboost")
    if model is None:
        return 0.5

    prob = model.predict_proba(features_scaled)[0][1]
    return float(prob)


def predict_logistic_regression(features_scaled: np.ndarray) -> float:
    """Get fraud probability from Logistic Regression."""
    model = _models.get("logistic_regression")
    if model is None:
        return 0.5

    prob = model.predict_proba(features_scaled)[0][1]
    return float(prob)


def compute_ml_score(feature_array: np.ndarray) -> dict:
    """
    Run ensemble prediction.
    Ensemble: 0.5 * XGBoost + 0.3 * Isolation Forest + 0.2 * Logistic Regression
    
    Args:
        feature_array: numpy array of shape (1, n_features) — UNSCALED
    
    Returns:
        dict with ml_score, individual scores, and explanations
    """
    explanations = []

    # Scale features
    scaler = _models.get("scaler")
    if scaler is not None:
        features_scaled = scaler.transform(feature_array)
    else:
        features_scaled = feature_array

    # Individual predictions
    iso_score = predict_isolation_forest(features_scaled)
    xgb_score = predict_xgboost(features_scaled)
    lr_score = predict_logistic_regression(features_scaled)

    # Ensemble
    ml_score = 0.5 * xgb_score + 0.3 * iso_score + 0.2 * lr_score
    ml_score = min(1.0, max(0.0, ml_score))

    # Generate explanations from model outputs
    if xgb_score > 0.6:
        explanations.append({
            "reason": f"ML pattern detection flagged this transaction (confidence: {xgb_score:.0%})",
            "source": "ml",
            "weight": round(xgb_score * 0.5, 3),
        })

    if iso_score > 0.6:
        explanations.append({
            "reason": f"Transaction pattern is statistically unusual (anomaly score: {iso_score:.0%})",
            "source": "ml",
            "weight": round(iso_score * 0.3, 3),
        })

    return {
        "ml_score": round(ml_score, 4),
        "individual_scores": {
            "xgboost": round(xgb_score, 4),
            "isolation_forest": round(iso_score, 4),
            "logistic_regression": round(lr_score, 4),
        },
        "explanations": explanations,
        "models_loaded": _models_loaded,
    }
