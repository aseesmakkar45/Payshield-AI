"""
PayShield AI - Risk Service (Central Orchestrator)
Calls all engines in parallel, aggregates scores, returns structured response.
"""

import time
from datetime import datetime
from backend.engines.behavior_engine import compute_behavior_score, build_user_profile
from backend.engines.feature_engine import extract_features, features_to_array
from backend.engines.ml_engine import compute_ml_score
from backend.engines.graph_engine import compute_graph_score
from backend.engines.rule_engine import compute_rule_score
from backend.engines.decision_engine import compute_final_risk


def assess_risk(transaction: dict) -> dict:
    """
    Central risk assessment orchestrator.
    Calls all 4 engines, aggregates scores, returns structured risk response.
    
    Transaction should contain:
        user_id, receiver_id, amount, timestamp (optional),
        device_id, lat, lon, hour, day_of_week, tx_velocity
    """
    start_time = time.perf_counter()

    user_id = transaction.get("user_id", "")
    receiver_id = transaction.get("receiver_id", "")

    # Parse hour from timestamp if not provided
    if "hour" not in transaction:
        ts = transaction.get("timestamp", "")
        if ts:
            try:
                dt = datetime.strptime(str(ts), "%Y-%m-%d %H:%M:%S")
                transaction["hour"] = dt.hour
                transaction["day_of_week"] = dt.weekday()
            except (ValueError, TypeError):
                transaction["hour"] = 12
                transaction["day_of_week"] = 0
        else:
            transaction["hour"] = datetime.now().hour
            transaction["day_of_week"] = datetime.now().weekday()

    if "tx_velocity" not in transaction:
        transaction["tx_velocity"] = 1

    # 1. Behavior Engine
    behavior_result = compute_behavior_score(user_id, transaction)
    profile = behavior_result["profile"]

    # 2. Feature Engineering + ML Engine
    features = extract_features(transaction, profile)
    feature_array = features_to_array(features)
    ml_result = compute_ml_score(feature_array)

    # 3. Graph Engine
    graph_result = compute_graph_score(user_id, receiver_id)

    # 4. Rule Engine
    rule_result = compute_rule_score(transaction, profile)

    # 5. Decision Engine
    decision = compute_final_risk(
        ml_score=ml_result["ml_score"],
        behavior_score=behavior_result["behavior_score"],
        graph_score=graph_result["graph_score"],
        rule_score=rule_result["rule_score"],
    )

    # 6. Aggregate explanations (top 3 across all engines)
    all_explanations = (
        behavior_result.get("explanations", []) +
        ml_result.get("explanations", []) +
        graph_result.get("explanations", []) +
        rule_result.get("explanations", [])
    )
    all_explanations.sort(key=lambda x: x.get("weight", 0), reverse=True)
    top_explanations = all_explanations[:5]

    latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

    return {
        "risk_score": decision["risk_score"],
        "risk_level": decision["risk_level"],
        "action": decision["action"],
        "action_description": decision["action_description"],
        "friction_type": decision["friction_type"],
        "explanations": top_explanations,
        "scores": {
            "ml_score": ml_result["ml_score"],
            "behavior_score": behavior_result["behavior_score"],
            "graph_score": graph_result["graph_score"],
            "rule_score": rule_result["rule_score"],
        },
        "score_breakdown": decision["score_breakdown"],
        "ml_details": ml_result.get("individual_scores", {}),
        "graph_metadata": graph_result.get("metadata", {}),
        "triggered_rules": rule_result.get("triggered_rules", []),
        "latency_ms": latency_ms,
        "timestamp": datetime.now().isoformat(),
        "transaction": {
            "user_id": user_id,
            "receiver_id": receiver_id,
            "amount": float(transaction.get("amount", 0)),
        },
    }
