"""
PayShield AI - FastAPI Backend Server
Central API layer with all endpoints, SSE streaming, and startup initialization.
"""

import sys
import os
import json
import asyncio
import time
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.engines.risk_service import assess_risk
from backend.engines.behavior_engine import build_user_profile, seed_history, add_transaction_to_history
from backend.engines.ml_engine import load_models
from backend.engines.graph_engine import initialize_graph, add_transaction, get_graph_data, compute_graph_score
from backend.engines.decision_engine import compute_final_risk
from backend.simulation.payment_gateway import process_payment
from backend.simulation.transaction_generator import (
    generate_normal_transaction, generate_amount_spike, generate_burst_attack,
    generate_fraud_ring, generate_sleeper_activation, SCENARIOS
)
from backend.cache import user_profile_cache

# --- Pydantic Models ---

class PaymentRequest(BaseModel):
    user_id: str
    receiver_id: str
    amount: float
    timestamp: Optional[str] = None
    device_id: Optional[str] = "DEFAULT"
    lat: Optional[float] = 0.0
    lon: Optional[float] = 0.0
    hour: Optional[int] = None
    day_of_week: Optional[int] = None
    tx_velocity: Optional[int] = 1

class RiskRequest(BaseModel):
    user_id: str
    receiver_id: str
    amount: float
    timestamp: Optional[str] = None
    device_id: Optional[str] = "DEFAULT"
    lat: Optional[float] = 0.0
    lon: Optional[float] = 0.0
    hour: Optional[int] = None
    day_of_week: Optional[int] = None
    tx_velocity: Optional[int] = 1

class ScenarioRequest(BaseModel):
    scenario: str  # normal_day, amount_spike, burst_attack, fraud_ring, sleeper_activation


# --- Transaction Store (in-memory for dashboard) ---
_live_transactions = []
MAX_LIVE_TRANSACTIONS = 500


def _store_transaction(txn_result: dict):
    """Store processed transaction for live feed."""
    _live_transactions.append(txn_result)
    if len(_live_transactions) > MAX_LIVE_TRANSACTIONS:
        _live_transactions.pop(0)


# --- App Lifespan ---

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    print("=" * 60)
    print("  PayShield AI - Starting Up")
    print("=" * 60)

    # 1. Load ML models into memory
    print("\n[1/3] Loading ML models...")
    load_models()

    # 2. Load synthetic data for history seeding
    print("[2/3] Seeding transaction history & graph...")
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "ml", "datasets", "synthetic_data.csv"
    )
    if os.path.exists(data_path):
        import pandas as pd
        df = pd.read_csv(data_path)
        transactions = df.to_dict("records")
        seed_history(transactions)
        initialize_graph(transactions)
        print(f"  -> Loaded {len(transactions)} historical transactions")
    else:
        print("  -> No historical data found. Running with empty history.")

    # 3. Warm up cache
    print("[3/3] Warming up caches...")
    for uid in [f"USR_{i:04d}" for i in range(1, 21)]:
        build_user_profile(uid)
    print(f"  -> Warmed {user_profile_cache.stats['size']} user profiles")

    print(f"\n{'=' * 60}")
    print("  PayShield AI - Ready! http://localhost:8000")
    print(f"{'=' * 60}\n")

    yield  # App is running

    print("\nPayShield AI shutting down...")


# --- App ---
app = FastAPI(
    title="PayShield AI",
    description="Real-Time Fraud Prevention Layer for UPI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Endpoints ---

@app.post("/initiate-payment")
async def initiate_payment(req: PaymentRequest):
    """
    Full payment flow:
    1. Compute risk score
    2. Return risk decision (adaptive friction applied on frontend)
    3. If user confirms → process through UPI simulation
    """
    txn = req.model_dump()

    # Set defaults
    if txn.get("hour") is None:
        txn["hour"] = datetime.now().hour
    if txn.get("day_of_week") is None:
        txn["day_of_week"] = datetime.now().weekday()
    if not txn.get("timestamp"):
        txn["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 1. Risk assessment
    risk_result = assess_risk(txn)

    # 2. Process payment through UPI simulation
    payment_result = process_payment(txn, risk_result["risk_level"])

    # 3. Add to history and graph
    add_transaction_to_history(txn)
    add_transaction(txn)

    # 4. Store for live feed
    combined = {
        **risk_result,
        "payment": payment_result,
        "txn_id": txn.get("txn_id", f"TXN_{int(time.time()*1000)}"),
    }
    _store_transaction(combined)

    return combined


@app.post("/risk-score")
async def get_risk_score(req: RiskRequest):
    """Standalone risk score computation (pre-PIN check)."""
    txn = req.model_dump()

    if txn.get("hour") is None:
        txn["hour"] = datetime.now().hour
    if txn.get("day_of_week") is None:
        txn["day_of_week"] = datetime.now().weekday()
    if not txn.get("timestamp"):
        txn["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    risk_result = assess_risk(txn)
    return risk_result


@app.get("/user-profile/{user_id}")
async def get_user_profile(user_id: str):
    """Get behavioral profile for a user."""
    profile = build_user_profile(user_id)
    if profile["tx_count"] == 0:
        raise HTTPException(status_code=404, detail=f"No history found for user {user_id}")
    return {
        "user_id": user_id,
        "profile": profile,
        "cache_stats": user_profile_cache.stats,
    }


@app.get("/receiver-risk/{receiver_id}")
async def get_receiver_risk(receiver_id: str):
    """Get trust score for a receiver."""
    graph_result = compute_graph_score("", receiver_id)

    # Simple trust score (inverse of graph risk)
    trust_score = 1.0 - graph_result["graph_score"]

    return {
        "receiver_id": receiver_id,
        "trust_score": round(trust_score, 4),
        "risk_flags": graph_result.get("explanations", []),
        "graph_metadata": graph_result.get("metadata", {}),
    }


@app.get("/graph-insights/{user_id}")
async def get_graph_insights(user_id: str):
    """Get graph intelligence for a user."""
    graph_data = get_graph_data(user_id)
    graph_score_result = compute_graph_score(user_id, "")

    return {
        "user_id": user_id,
        "graph_score": graph_score_result["graph_score"],
        "flags": graph_score_result.get("explanations", []),
        "metadata": graph_score_result.get("metadata", {}),
        "visualization": graph_data,
    }


@app.get("/graph-data")
async def get_full_graph_data():
    """Get full graph data for dashboard visualization."""
    return get_graph_data()


@app.get("/transactions/live")
async def live_transaction_feed():
    """SSE endpoint for real-time transaction streaming."""
    async def event_generator():
        last_index = len(_live_transactions)
        while True:
            if len(_live_transactions) > last_index:
                new_txns = _live_transactions[last_index:]
                for txn in new_txns:
                    yield f"data: {json.dumps(txn, default=str)}\n\n"
                last_index = len(_live_transactions)
            await asyncio.sleep(0.5)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


@app.get("/transactions/recent")
async def get_recent_transactions(limit: int = 50):
    """Get recent processed transactions."""
    return {
        "transactions": _live_transactions[-limit:],
        "total": len(_live_transactions),
    }


@app.post("/scenarios/trigger")
async def trigger_scenario(req: ScenarioRequest):
    """Trigger a demo scenario for hackathon presentation."""
    scenario_name = req.scenario

    if scenario_name not in SCENARIOS:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown scenario: {scenario_name}. Available: {list(SCENARIOS.keys())}"
        )

    generator = SCENARIOS[scenario_name]
    result = generator()

    # Handle single or list of transactions
    if isinstance(result, list):
        txns = result
    else:
        txns = [result]

    results = []
    for txn in txns:
        if txn.get("hour") is None:
            txn["hour"] = datetime.now().hour
        if txn.get("day_of_week") is None:
            txn["day_of_week"] = datetime.now().weekday()

        risk_result = assess_risk(txn)
        payment_result = process_payment(txn, risk_result["risk_level"])

        add_transaction_to_history(txn)
        add_transaction(txn)

        combined = {
            **risk_result,
            "payment": payment_result,
            "txn_id": txn.get("txn_id", f"TXN_{int(time.time()*1000)}"),
            "scenario": txn.get("scenario", scenario_name),
        }
        _store_transaction(combined)
        results.append(combined)

    return {
        "scenario": scenario_name,
        "transactions_processed": len(results),
        "results": results,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "PayShield AI",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "cache_stats": user_profile_cache.stats,
        "live_transactions": len(_live_transactions),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8001, reload=True)
