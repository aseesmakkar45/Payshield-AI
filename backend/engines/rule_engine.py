"""
PayShield AI - Rule Engine
Hardcoded heuristic rules for fraud detection.
Fast, interpretable, and always available.
"""

from typing import List


def compute_rule_score(transaction: dict, profile: dict) -> dict:
    """
    Evaluate transaction against hardcoded fraud rules.
    Each rule returns 0 or 1 with a weight.
    
    Rules:
    1. Amount spike (>5x avg)     - weight 0.30
    2. Unusual hour (1AM-4AM)     - weight 0.15
    3. New receiver               - weight 0.20
    4. Rapid burst (velocity >3)  - weight 0.25
    5. Device mismatch            - weight 0.10
    """

    triggered_rules = []
    explanations = []

    amount = float(transaction.get("amount", 0))
    hour = int(transaction.get("hour", 12))
    receiver_id = transaction.get("receiver_id", "")
    device_id = transaction.get("device_id", "")
    velocity = int(transaction.get("tx_velocity", 1))

    avg_amount = profile.get("avg_amount", amount)
    frequent_receivers = profile.get("frequent_receivers", [])
    usual_device = profile.get("usual_device", device_id)

    # Rule 1: Amount spike
    if avg_amount > 0 and amount > avg_amount * 5:
        multiplier = round(amount / avg_amount, 1)
        triggered_rules.append(("amount_spike", 0.30))
        explanations.append({
            "reason": f"Amount ₹{amount:,.0f} is {multiplier}x your average spending (₹{avg_amount:,.0f})",
            "source": "rules",
            "weight": 0.30,
        })

    # Rule 2: Unusual hour
    if 1 <= hour <= 4:
        triggered_rules.append(("unusual_hour", 0.15))
        explanations.append({
            "reason": f"Transaction at {hour}:00 AM — unusual hours (1-4 AM)",
            "source": "rules",
            "weight": 0.15,
        })

    # Rule 3: New receiver
    if receiver_id not in frequent_receivers:
        triggered_rules.append(("new_receiver", 0.20))
        explanations.append({
            "reason": "Sending to a receiver you haven't transacted with before",
            "source": "rules",
            "weight": 0.20,
        })

    # Rule 4: Rapid burst
    if velocity >= 3:
        triggered_rules.append(("rapid_burst", 0.25))
        explanations.append({
            "reason": f"High transaction velocity: {velocity} transactions in recent window",
            "source": "rules",
            "weight": 0.25,
        })

    # Rule 5: Device mismatch
    if usual_device and device_id and device_id != usual_device:
        triggered_rules.append(("device_mismatch", 0.10))
        explanations.append({
            "reason": "Transaction from an unfamiliar device",
            "source": "rules",
            "weight": 0.10,
        })

    # Calculate rule score (sum of weights of triggered rules)
    rule_score = sum(w for _, w in triggered_rules)
    rule_score = min(1.0, rule_score)

    explanations.sort(key=lambda x: x["weight"], reverse=True)

    return {
        "rule_score": round(rule_score, 4),
        "triggered_rules": [r[0] for r in triggered_rules],
        "explanations": explanations[:3],
    }
