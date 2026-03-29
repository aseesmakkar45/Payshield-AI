"""Quick API test for PayShield AI"""
import urllib.request
import json

BASE = "http://localhost:8001"

def post(endpoint, data):
    req = urllib.request.Request(
        f"{BASE}{endpoint}",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"}
    )
    r = urllib.request.urlopen(req)
    return json.loads(r.read())

def get(endpoint):
    r = urllib.request.urlopen(f"{BASE}{endpoint}")
    return json.loads(r.read())

print("=" * 60)
print("PayShield AI - API Test Suite")
print("=" * 60)

# 1. Health check
h = get("/health")
print(f"\n[1] Health: {h['status']} | Txns: {h['live_transactions']}")

# 2. Normal payment risk
print("\n[2] Normal payment (USR_0001 -> RCV_0001, Rs.500)")
r = post("/risk-score", {"user_id": "USR_0001", "receiver_id": "RCV_0001", "amount": 500})
print(f"    Score: {r['risk_score']:.4f} | Level: {r['risk_level']} | Action: {r['action']}")
print(f"    Latency: {r['latency_ms']}ms")

# 3. Fraud spike
print("\n[3] Amount spike (USR_0001 -> RCV_0091, Rs.75000)")
r = post("/risk-score", {"user_id": "USR_0001", "receiver_id": "RCV_0091", "amount": 75000})
print(f"    Score: {r['risk_score']:.4f} | Level: {r['risk_level']} | Action: {r['action']}")
print(f"    Latency: {r['latency_ms']}ms")
for e in r.get("explanations", [])[:3]:
    print(f"    → {e['reason']}")

# 4. Full payment flow
print("\n[4] Full payment (initiate-payment)")
r = post("/initiate-payment", {"user_id": "USR_0010", "receiver_id": "RCV_0005", "amount": 1200})
print(f"    Risk: {r['risk_level']} | Payment: {r['payment']['status']} | UPI: {r['payment']['upi_reference']}")

# 5. Trigger scenario
print("\n[5] Trigger fraud ring scenario")
r = post("/scenarios/trigger", {"scenario": "fraud_ring"})
print(f"    Processed: {r['transactions_processed']} transactions")
for res in r["results"]:
    print(f"    → {res['transaction']['user_id']}: Score {res['risk_score']:.4f} ({res['risk_level']})")

# 6. User profile
print("\n[6] User profile (USR_0001)")
r = get("/user-profile/USR_0001")
p = r["profile"]
print(f"    Avg amount: Rs.{p['avg_amount']:.0f} | Tx count: {p['tx_count']} | Freq receivers: {len(p['frequent_receivers'])}")

# 7. Recent transactions
print("\n[7] Recent transactions")
r = get("/transactions/recent?limit=5")
print(f"    Total: {r['total']} | Last 5:")
for t in r["transactions"][-5:]:
    print(f"    → {t['transaction']['user_id']} Rs.{t['transaction']['amount']:,.0f} [{t['risk_level']}]")

print("\n" + "=" * 60)
print("All tests passed! Backend is fully operational.")
print("=" * 60)
