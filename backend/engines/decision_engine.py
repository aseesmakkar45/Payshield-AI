"""
PayShield AI - Decision Engine
Aggregates all engine scores into a final risk decision.
Applies adaptive friction — NEVER blocks transactions.
"""


def compute_final_risk(ml_score: float, behavior_score: float,
                       graph_score: float, rule_score: float) -> dict:
    """
    Compute final risk score using weighted formula:
    Risk = 0.4 * ML + 0.3 * Behavior + 0.2 * Graph + 0.1 * Rules
    
    Returns risk_level and adaptive friction action.
    """

    final_score = (
        0.4 * ml_score +
        0.3 * behavior_score +
        0.2 * graph_score +
        0.1 * rule_score
    )
    final_score = min(1.0, max(0.0, final_score))

    # Determine risk level and action
    if final_score < 0.3:
        risk_level = "LOW"
        action = "allow"
        action_description = "Payment proceeds normally — no friction applied"
        friction_type = "none"
    elif final_score < 0.6:
        risk_level = "MEDIUM"
        action = "warn"
        action_description = "Warning displayed — user asked to review payment details"
        friction_type = "warning_sheet"
    elif final_score < 0.85:
        risk_level = "HIGH"
        action = "strong_friction"
        action_description = "Strong friction — re-confirmation required with delay"
        friction_type = "delay_confirm"
    else:
        risk_level = "CRITICAL"
        action = "enhanced_friction"
        action_description = "Enhanced friction — mandatory review with report option"
        friction_type = "full_review"

    return {
        "risk_score": round(final_score, 4),
        "risk_level": risk_level,
        "action": action,
        "action_description": action_description,
        "friction_type": friction_type,
        "score_breakdown": {
            "ml_contribution": round(0.4 * ml_score, 4),
            "behavior_contribution": round(0.3 * behavior_score, 4),
            "graph_contribution": round(0.2 * graph_score, 4),
            "rule_contribution": round(0.1 * rule_score, 4),
        },
    }
