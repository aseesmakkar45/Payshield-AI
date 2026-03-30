"""
PayShield AI - Feature Engine
Transforms raw transactions into ML-ready feature vectors.
"""

import numpy as np
from typing import Dict
from backend.engines.behavior_engine import build_user_profile


def extract_features(transaction: dict, profile: dict = None) -> Dict[str, float]:
    """
    Convert a raw transaction into a feature vector for ML inference.
    Returns dict of feature_name -> value.
    """
    user_id = transaction.get("user_id", "")
    amount = float(transaction.get("amount", 0))
    hour = int(transaction.get("hour", 12))
    day_of_week = int(transaction.get("day_of_week", 0))
    device_id = transaction.get("device_id", "")
    receiver_id = transaction.get("receiver_id", "")

    if profile is None:
        profile = build_user_profile(user_id)

    avg_amount = profile.get("avg_amount", amount)
    std_amount = profile.get("std_amount", 1)
    if std_amount == 0:
        std_amount = 1

    # Feature computation
    features = {
        "amount_log": float(np.log1p(amount)),
        "amount_deviation_ratio": float((amount - avg_amount) / std_amount),
        "hour": float(hour),
        "day_of_week": float(day_of_week),
        "is_weekend": 1.0 if day_of_week >= 5 else 0.0,
        "is_odd_hour": 1.0 if 1 <= hour <= 4 else 0.0,
        "is_new_receiver": 1.0 if receiver_id not in profile.get("frequent_receivers", []) else 0.0,
        "tx_velocity": float(transaction.get("tx_velocity", 1)),
        "is_high_amount": 1.0 if amount > 10000 else 0.0,
        "user_avg_amount": float(avg_amount),
        "user_std_amount": float(std_amount),
        "user_tx_count": float(profile.get("tx_count", 0)),
    }

    return features


def features_to_array(features: dict) -> np.ndarray:
    """Convert feature dict to numpy array in correct order for ML models."""
    feature_order = [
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
    return np.array([[features.get(f, 0.0) for f in feature_order]])
