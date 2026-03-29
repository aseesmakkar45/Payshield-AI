# PayShield AI — Real-Time Fraud Prevention Layer for UPI

## 🔗 Live Links & Access
- **Frontend App & Analyst Dashboard**: [http://localhost:5173](http://localhost:5173) 
*(Ensure the frontend server is running locally to access)*
- **Backend API Docs (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 🏦 Overview

PayShield AI is a production-grade prototype of a real-time fraud detection and prevention system integrated into a UPI payment flow. It intercepts payments **before UPI PIN entry**, computes a fraud risk score in **<100ms**, and applies **adaptive friction** — never blocking transactions.

## 🚀 Quick Start

### Prerequisites
- Python 3.10+ (conda env: `finohack`)
- Node.js 18+

### Start Backend
```bash
conda activate finohack
cd payshield-ai
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### Start Frontend
```bash
cd payshield-ai/frontend
npm install
npm run dev
```

## 🏗️ Architecture

```
User App (Paytm-like) → Payment API (FastAPI) → Risk Service → Decision Engine → UPI Simulation
                                                    ↓
                                    ML Engine (3-model ensemble)
                                    Behavior Engine (cached profiles)
                                    Graph Engine (incremental NetworkX)
                                    Rule Engine (5 heuristic rules)
```

## 🧠 AI Engines

| Engine | Technology | Latency | Purpose |
|--------|-----------|---------|---------|
| ML Engine | XGBoost + Isolation Forest + Logistic Regression | <10ms | Pattern-based fraud detection |
| Behavior Engine | Statistical profiling | <5ms | User anomaly detection |
| Graph Engine | NetworkX (incremental) | <15ms | Fraud cluster/ring detection |
| Rule Engine | Heuristic rules | <2ms | Known fraud pattern matching |

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/initiate-payment` | POST | Full payment flow with risk check |
| `/risk-score` | POST | Standalone risk scoring |
| `/user-profile/{id}` | GET | User behavioral profile |
| `/receiver-risk/{id}` | GET | Receiver trust score |
| `/graph-insights/{id}` | GET | Graph intelligence |
| `/transactions/live` | GET (SSE) | Real-time transaction stream |
| `/scenarios/trigger` | POST | Trigger demo fraud scenarios |

## 🎮 Demo Scenarios

| Scenario | Trigger | Expected Risk |
|----------|---------|--------------|
| Normal Payment | ₹500 to frequent contact | LOW |
| Amount Spike | ₹75,000 to flagged receiver | HIGH |
| Fraud Ring | Circular transactions | HIGH |
| Sleeper Activation | Dormant account + new device | HIGH |
| Burst Attack | 5 rapid transactions | MEDIUM-HIGH |

## ⚖️ Risk Formula

```
Risk Score = 0.4 × ML + 0.3 × Behavior + 0.2 × Graph + 0.1 × Rules
```

| Range | Level | UX Action |
|-------|-------|-----------|
| 0.0–0.3 | LOW | Silent pass |
| 0.3–0.6 | MEDIUM | Warning bottom-sheet |
| 0.6–0.85 | HIGH | Strong friction + delay |
| 0.85–1.0 | CRITICAL | Enhanced friction + report |

## 🔑 Key Design Decisions

1. **No blocking** — Adaptive friction only (NPCI compliant)
2. **Pre-PIN intervention** — Risk check before UPI PIN entry
3. **Explainable AI** — Top-3 reasons with specific numbers
4. **In-memory caching** — User profiles, models, graph centrality
5. **Incremental graph** — No full recomputation per request
