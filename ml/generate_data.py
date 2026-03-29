"""
PayShield AI - Synthetic Transaction Data Generator
Generates 10,000+ realistic UPI transactions with 5 fraud scenarios.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

# --- Configuration ---
NUM_USERS = 200
NUM_RECEIVERS = 300
NUM_NORMAL_TXN = 9000
NUM_FRAUD_TXN = 1000
DEVICES = [f"DEV_{i:03d}" for i in range(1, 251)]
CITIES = [
    (28.6139, 77.2090, "Delhi"),
    (19.0760, 72.8777, "Mumbai"),
    (12.9716, 77.5946, "Bangalore"),
    (13.0827, 80.2707, "Chennai"),
    (22.5726, 88.3639, "Kolkata"),
    (17.3850, 78.4867, "Hyderabad"),
    (23.0225, 72.5714, "Ahmedabad"),
    (18.5204, 73.8567, "Pune"),
]

# Assign each user a "home" city, usual device, and spending profile
USER_PROFILES = {}
for i in range(1, NUM_USERS + 1):
    uid = f"USR_{i:04d}"
    city = random.choice(CITIES)
    USER_PROFILES[uid] = {
        "home_city": city,
        "usual_device": random.choice(DEVICES),
        "avg_amount": random.uniform(200, 5000),
        "std_amount": random.uniform(50, 500),
        "preferred_hours": random.sample(range(8, 22), k=random.randint(4, 8)),
        "frequent_receivers": [f"RCV_{random.randint(1, NUM_RECEIVERS):04d}" for _ in range(random.randint(3, 10))],
    }


def generate_timestamp(start_date, end_date, preferred_hours=None):
    """Generate a random timestamp, optionally biased toward preferred hours."""
    delta = end_date - start_date
    random_seconds = random.randint(0, int(delta.total_seconds()))
    ts = start_date + timedelta(seconds=random_seconds)
    if preferred_hours:
        ts = ts.replace(hour=random.choice(preferred_hours))
    return ts


def add_location_noise(lat, lon, noise_km=5):
    """Add small GPS noise to simulate real location data."""
    noise_lat = random.uniform(-noise_km / 111, noise_km / 111)
    noise_lon = random.uniform(-noise_km / 111, noise_km / 111)
    return round(lat + noise_lat, 6), round(lon + noise_lon, 6)


def generate_normal_transactions(n):
    """Generate realistic normal (non-fraud) transactions."""
    transactions = []
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)

    for _ in range(n):
        uid = random.choice(list(USER_PROFILES.keys()))
        profile = USER_PROFILES[uid]

        # Normal amount from user's spending distribution
        amount = max(10, np.random.normal(profile["avg_amount"], profile["std_amount"]))
        amount = round(amount, 2)

        # Use frequent receiver most of the time
        if random.random() < 0.85:
            receiver = random.choice(profile["frequent_receivers"])
        else:
            receiver = f"RCV_{random.randint(1, NUM_RECEIVERS):04d}"

        ts = generate_timestamp(start_date, end_date, profile["preferred_hours"])
        lat, lon = add_location_noise(*profile["home_city"][:2])

        transactions.append({
            "user_id": uid,
            "receiver_id": receiver,
            "amount": amount,
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "device_id": profile["usual_device"],
            "lat": lat,
            "lon": lon,
            "is_fraud": 0,
            "fraud_type": "none",
        })

    return transactions


def generate_amount_spike_fraud(n):
    """Fraud: Sudden massive amount (5-20x average)."""
    transactions = []
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)

    for _ in range(n):
        uid = random.choice(list(USER_PROFILES.keys()))
        profile = USER_PROFILES[uid]

        # Spike: 5x to 20x the user's average
        multiplier = random.uniform(5, 20)
        amount = round(profile["avg_amount"] * multiplier, 2)

        # Often to a new receiver
        receiver = f"RCV_{random.randint(NUM_RECEIVERS + 1, NUM_RECEIVERS + 100):04d}"
        ts = generate_timestamp(start_date, end_date)
        lat, lon = add_location_noise(*profile["home_city"][:2])

        transactions.append({
            "user_id": uid,
            "receiver_id": receiver,
            "amount": amount,
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "device_id": profile["usual_device"],
            "lat": lat,
            "lon": lon,
            "is_fraud": 1,
            "fraud_type": "amount_spike",
        })

    return transactions


def generate_burst_fraud(n):
    """Fraud: Rapid burst of transactions (5+ in 2 minutes)."""
    transactions = []
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)

    num_bursts = n // 5
    for _ in range(num_bursts):
        uid = random.choice(list(USER_PROFILES.keys()))
        profile = USER_PROFILES[uid]
        base_ts = generate_timestamp(start_date, end_date)

        for j in range(5):
            amount = round(random.uniform(1000, 10000), 2)
            receiver = f"RCV_{random.randint(1, NUM_RECEIVERS):04d}"
            ts = base_ts + timedelta(seconds=random.randint(5, 120))
            lat, lon = add_location_noise(*profile["home_city"][:2])

            transactions.append({
                "user_id": uid,
                "receiver_id": receiver,
                "amount": amount,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "device_id": profile["usual_device"],
                "lat": lat,
                "lon": lon,
                "is_fraud": 1,
                "fraud_type": "burst",
            })

    return transactions


def generate_odd_hour_fraud(n):
    """Fraud: Transactions between 1AM-4AM."""
    transactions = []
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)

    for _ in range(n):
        uid = random.choice(list(USER_PROFILES.keys()))
        profile = USER_PROFILES[uid]

        amount = round(random.uniform(5000, 50000), 2)
        receiver = f"RCV_{random.randint(1, NUM_RECEIVERS):04d}"
        ts = generate_timestamp(start_date, end_date)
        ts = ts.replace(hour=random.randint(1, 4), minute=random.randint(0, 59))

        # Use a different device (stolen phone scenario)
        diff_device = random.choice(DEVICES)
        while diff_device == profile["usual_device"]:
            diff_device = random.choice(DEVICES)

        # Different city
        diff_city = random.choice(CITIES)
        lat, lon = add_location_noise(*diff_city[:2])

        transactions.append({
            "user_id": uid,
            "receiver_id": receiver,
            "amount": amount,
            "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "device_id": diff_device,
            "lat": lat,
            "lon": lon,
            "is_fraud": 1,
            "fraud_type": "odd_hour",
        })

    return transactions


def generate_fraud_ring(n):
    """Fraud: Circular transactions between a cluster of users."""
    transactions = []
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2025, 12, 31)

    num_rings = n // 5
    for ring_id in range(num_rings):
        # Create a ring of 5 users
        ring_users = random.sample(list(USER_PROFILES.keys()), 5)

        base_ts = generate_timestamp(start_date, end_date)
        for j in range(5):
            sender = ring_users[j]
            receiver_user = ring_users[(j + 1) % 5]
            # Map user to receiver ID format for consistency
            receiver = f"RCV_RING_{ring_id}_{j}"
            profile = USER_PROFILES[sender]

            amount = round(random.uniform(10000, 100000), 2)
            ts = base_ts + timedelta(minutes=random.randint(1, 30))
            lat, lon = add_location_noise(*profile["home_city"][:2])

            transactions.append({
                "user_id": sender,
                "receiver_id": receiver,
                "amount": amount,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "device_id": profile["usual_device"],
                "lat": lat,
                "lon": lon,
                "is_fraud": 1,
                "fraud_type": "fraud_ring",
            })

    return transactions


def main():
    print("=" * 60)
    print("PayShield AI - Synthetic Data Generator")
    print("=" * 60)

    # Generate each category
    print("\n[1/5] Generating normal transactions...")
    normal = generate_normal_transactions(NUM_NORMAL_TXN)
    print(f"  → {len(normal)} normal transactions")

    print("[2/5] Generating amount spike fraud...")
    spike = generate_amount_spike_fraud(int(NUM_FRAUD_TXN * 0.25))
    print(f"  → {len(spike)} amount spike frauds")

    print("[3/5] Generating burst fraud...")
    burst = generate_burst_fraud(int(NUM_FRAUD_TXN * 0.20))
    print(f"  → {len(burst)} burst frauds")

    print("[4/5] Generating odd hour fraud...")
    odd = generate_odd_hour_fraud(int(NUM_FRAUD_TXN * 0.15))
    print(f"  → {len(odd)} odd hour frauds")

    print("[5/5] Generating fraud ring transactions...")
    ring = generate_fraud_ring(int(NUM_FRAUD_TXN * 0.20))
    print(f"  → {len(ring)} fraud ring transactions")

    # Combine and shuffle
    all_txn = normal + spike + burst + odd + ring
    random.shuffle(all_txn)

    df = pd.DataFrame(all_txn)

    # Save
    output_dir = os.path.join(os.path.dirname(__file__), "datasets")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "synthetic_data.csv")
    df.to_csv(output_path, index=False)

    print(f"\n{'=' * 60}")
    print(f"Dataset saved to: {output_path}")
    print(f"Total transactions: {len(df)}")
    print(f"Fraud transactions: {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.1f}%)")
    print(f"Fraud types:\n{df[df['is_fraud']==1]['fraud_type'].value_counts().to_string()}")
    print(f"Unique users: {df['user_id'].nunique()}")
    print(f"Unique receivers: {df['receiver_id'].nunique()}")
    print(f"Amount range: ₹{df['amount'].min():.2f} - ₹{df['amount'].max():.2f}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
