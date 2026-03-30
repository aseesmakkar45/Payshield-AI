"""
PayShield AI - Transaction Generator
Generates real-time transaction streams for demo and dashboard.
Supports scripted fraud scenarios for hackathon presentation.
"""

import random
import time
import uuid
from datetime import datetime
from typing import List, Dict, Generator

# User pool for simulation
DEMO_USERS = [f"USR_{i:04d}" for i in range(1, 51)]
DEMO_RECEIVERS = [f"RCV_{i:04d}" for i in range(1, 101)]
DEMO_DEVICES = [f"DEV_{i:03d}" for i in range(1, 31)]
FRAUD_RING_USERS = ["USR_0042", "USR_0043", "USR_0044", "USR_0045", "USR_0046"]
FLAGGED_RECEIVERS = ["RCV_0091", "RCV_0092", "RCV_0093"]

# Cities for location
CITIES = {
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Bangalore": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Kolkata": (22.5726, 88.3639),
}


def _random_location():
    city_name = random.choice(list(CITIES.keys()))
    lat, lon = CITIES[city_name]
    return {
        "lat": round(lat + random.uniform(-0.05, 0.05), 6),
        "lon": round(lon + random.uniform(-0.05, 0.05), 6),
        "city": city_name,
    }


def generate_normal_transaction() -> dict:
    """Generate a single normal (legitimate) transaction."""
    user = random.choice(DEMO_USERS)
    loc = _random_location()
    
    return {
        "txn_id": uuid.uuid4().hex[:12],
        "user_id": user,
        "receiver_id": random.choice(DEMO_RECEIVERS),
        "amount": round(random.uniform(50, 5000), 2),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "device_id": random.choice(DEMO_DEVICES[:10]),  # Usual devices
        "lat": loc["lat"],
        "lon": loc["lon"],
        "hour": datetime.now().hour,
        "day_of_week": datetime.now().weekday(),
        "tx_velocity": random.randint(1, 2),
        "scenario": "normal",
    }


def generate_amount_spike() -> dict:
    """Generate an amount spike fraud transaction."""
    user = random.choice(DEMO_USERS[:20])
    loc = _random_location()
    
    return {
        "txn_id": uuid.uuid4().hex[:12],
        "user_id": user,
        "receiver_id": random.choice(FLAGGED_RECEIVERS),
        "amount": round(random.uniform(25000, 100000), 2),  # Very high
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "device_id": random.choice(DEMO_DEVICES),
        "lat": loc["lat"],
        "lon": loc["lon"],
        "hour": datetime.now().hour,
        "day_of_week": datetime.now().weekday(),
        "tx_velocity": 1,
        "scenario": "amount_spike",
    }


def generate_burst_attack() -> List[dict]:
    """Generate a burst of rapid transactions (5 in 30 seconds)."""
    user = random.choice(DEMO_USERS[:10])
    loc = _random_location()
    txns = []
    
    for i in range(5):
        txns.append({
            "txn_id": uuid.uuid4().hex[:12],
            "user_id": user,
            "receiver_id": random.choice(DEMO_RECEIVERS),
            "amount": round(random.uniform(2000, 15000), 2),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "device_id": random.choice(DEMO_DEVICES[:5]),
            "lat": loc["lat"],
            "lon": loc["lon"],
            "hour": datetime.now().hour,
            "day_of_week": datetime.now().weekday(),
            "tx_velocity": i + 1,  # Increasing velocity
            "scenario": "burst_attack",
        })
    
    return txns


def generate_fraud_ring() -> List[dict]:
    """Generate circular transactions in a fraud ring."""
    txns = []
    
    for i in range(len(FRAUD_RING_USERS)):
        sender = FRAUD_RING_USERS[i]
        receiver = FRAUD_RING_USERS[(i + 1) % len(FRAUD_RING_USERS)]
        loc = _random_location()
        
        txns.append({
            "txn_id": uuid.uuid4().hex[:12],
            "user_id": sender,
            "receiver_id": receiver,
            "amount": round(random.uniform(20000, 80000), 2),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "device_id": random.choice(DEMO_DEVICES),
            "lat": loc["lat"],
            "lon": loc["lon"],
            "hour": datetime.now().hour,
            "day_of_week": datetime.now().weekday(),
            "tx_velocity": 1,
            "scenario": "fraud_ring",
        })
    
    return txns


def generate_sleeper_activation() -> dict:
    """Generate a sleeper account activation (dormant → suddenly active)."""
    loc = _random_location()
    # Different city from usual for the sleeper
    diff_city = random.choice(list(CITIES.keys()))
    diff_lat, diff_lon = CITIES[diff_city]
    
    return {
        "txn_id": uuid.uuid4().hex[:12],
        "user_id": "USR_0199",  # A rarely-seen user
        "receiver_id": random.choice(FLAGGED_RECEIVERS),
        "amount": round(random.uniform(30000, 90000), 2),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "device_id": "DEV_NEW",  # New device
        "lat": round(diff_lat + random.uniform(-0.05, 0.05), 6),
        "lon": round(diff_lon + random.uniform(-0.05, 0.05), 6),
        "hour": random.randint(1, 4),  # Odd hours
        "day_of_week": datetime.now().weekday(),
        "tx_velocity": 1,
        "scenario": "sleeper_activation",
    }


def transaction_stream(interval: float = 1.0) -> Generator[dict, None, None]:
    """
    Continuous transaction stream generator.
    Mix of ~90% normal, ~10% suspicious.
    """
    while True:
        roll = random.random()
        if roll < 0.90:
            yield generate_normal_transaction()
        elif roll < 0.94:
            yield generate_amount_spike()
        elif roll < 0.97:
            for txn in generate_burst_attack():
                yield txn
        elif roll < 0.99:
            yield generate_sleeper_activation()
        else:
            for txn in generate_fraud_ring():
                yield txn
        
        time.sleep(interval)


# Scenario registry for demo triggering
SCENARIOS = {
    "normal_day": generate_normal_transaction,
    "amount_spike": generate_amount_spike,
    "burst_attack": generate_burst_attack,
    "fraud_ring": generate_fraud_ring,
    "sleeper_activation": generate_sleeper_activation,
}
