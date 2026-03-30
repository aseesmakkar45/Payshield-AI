"""
PayShield AI - Behavior Engine
Builds per-user behavioral profiles and detects anomalies.
"""

import numpy as np
from typing import Dict, List, Optional
from backend.cache import user_profile_cache


# In-memory transaction history for profile building
_transaction_history: Dict[str, List[dict]] = {}


def add_transaction_to_history(txn: dict):
    """Append a transaction to user's history."""
    uid = txn["user_id"]
    if uid not in _transaction_history:
        _transaction_history[uid] = []
    _transaction_history[uid].append(txn)
    # Invalidate cache so profile gets rebuilt
    user_profile_cache.invalidate(f"profile_{uid}")


def seed_history(transactions: List[dict]):
    """Seed transaction history from dataset (startup)."""
    _transaction_history.clear()
    for txn in transactions:
        uid = txn["user_id"]
        if uid not in _transaction_history:
            _transaction_history[uid] = []
        _transaction_history[uid].append(txn)


def build_user_profile(user_id: str) -> dict:
    """Build or retrieve cached behavioral profile for a user."""

    # Check cache first
    cached = user_profile_cache.get(f"profile_{user_id}")
    if cached:
        return cached

    history = _transaction_history.get(user_id, [])

    if not history:
        profile = {
            "user_id": user_id,
            "avg_amount": 0,
            "std_amount": 0,
            "min_amount": 0,
            "max_amount": 0,
            "tx_count": 0,
            "frequent_receivers": [],
            "preferred_hours": [],
            "tx_frequency_per_day": 0,
            "usual_device": None,
            "usual_location": None,
        }
        user_profile_cache.set(f"profile_{user_id}", profile, ttl=60)
        return profile

    amounts = [t["amount"] for t in history]
    receivers = [t["receiver_id"] for t in history]
    hours = [int(t.get("hour", 12)) if "hour" in t else 12 for t in history]
    devices = [t.get("device_id", "") for t in history]

    # Compute frequent receivers (top 5)
    from collections import Counter
    receiver_counts = Counter(receivers)
    frequent_receivers = [r for r, _ in receiver_counts.most_common(5)]

    # Usual device (most common)
    device_counts = Counter(devices)
    usual_device = device_counts.most_common(1)[0][0] if devices else None

    # Preferred hours (hours with >10% of transactions)
    hour_counts = Counter(hours)
    total = len(hours)
    preferred_hours = [h for h, c in hour_counts.items() if c / total > 0.1]

    profile = {
        "user_id": user_id,
        "avg_amount": float(np.mean(amounts)),
        "std_amount": float(np.std(amounts)) if len(amounts) > 1 else float(np.mean(amounts)) * 0.3,
        "min_amount": float(np.min(amounts)),
        "max_amount": float(np.max(amounts)),
        "tx_count": len(history),
        "frequent_receivers": frequent_receivers,
        "preferred_hours": preferred_hours,
        "tx_frequency_per_day": len(history) / 365,
        "usual_device": usual_device,
        "usual_location": None,
    }

    user_profile_cache.set(f"profile_{user_id}", profile, ttl=60)
    return profile


def compute_behavior_score(user_id: str, transaction: dict) -> dict:
    """
    Compute behavioral anomaly score for a transaction.
    Returns score (0-1) and explanations.
    """
    profile = build_user_profile(user_id)
    explanations = []
    sub_scores = []

    amount = transaction.get("amount", 0)
    receiver_id = transaction.get("receiver_id", "")
    device_id = transaction.get("device_id", "")
    hour = transaction.get("hour", 12)

    if profile["tx_count"] == 0:
        return {
            "behavior_score": 0.5,
            "explanations": [{"reason": "New user with no transaction history", "source": "behavior", "weight": 0.3}],
            "profile": profile,
        }

    # 1. Amount deviation
    avg = profile["avg_amount"]
    std = profile["std_amount"] if profile["std_amount"] > 0 else 1
    deviation = (amount - avg) / std
    amount_score = min(1.0, max(0.0, abs(deviation) / 5.0))
    sub_scores.append(("amount", amount_score, 0.35))

    if deviation > 3:
        multiplier = round(amount / avg, 1) if avg > 0 else 0
        explanations.append({
            "reason": f"Amount ₹{amount:,.0f} is {multiplier}x your average (₹{avg:,.0f})",
            "source": "behavior",
            "weight": round(amount_score * 0.35, 3),
        })

    # 2. New receiver
    is_new = receiver_id not in profile["frequent_receivers"]
    new_score = 0.7 if is_new else 0.0
    sub_scores.append(("receiver", new_score, 0.25))

    if is_new and amount > avg * 2:
        explanations.append({
            "reason": f"First transaction to this receiver with high amount",
            "source": "behavior",
            "weight": round(new_score * 0.25, 3),
        })

    # 3. Time anomaly
    preferred = profile["preferred_hours"]
    time_score = 0.0
    if preferred and hour not in preferred:
        time_score = 0.5
        if 1 <= hour <= 4:
            time_score = 0.9
            explanations.append({
                "reason": f"Transaction at unusual hour ({hour}:00) — outside your pattern",
                "source": "behavior",
                "weight": round(time_score * 0.2, 3),
            })
    sub_scores.append(("time", time_score, 0.2))

    # 4. Device mismatch
    device_score = 0.0
    if profile["usual_device"] and device_id != profile["usual_device"]:
        device_score = 0.8
        explanations.append({
            "reason": f"Transaction from unfamiliar device",
            "source": "behavior",
            "weight": round(device_score * 0.2, 3),
        })
    sub_scores.append(("device", device_score, 0.2))

    # Weighted combination
    behavior_score = sum(s * w for _, s, w in sub_scores)
    behavior_score = min(1.0, max(0.0, behavior_score))

    # Sort explanations by weight
    explanations.sort(key=lambda x: x["weight"], reverse=True)

    return {
        "behavior_score": round(behavior_score, 4),
        "explanations": explanations[:3],
        "profile": profile,
    }
