"""
PayShield AI - Payment Gateway Simulation
Simulates NPCI UPI processing layer.
NEVER blocks transactions — only adds realistic processing delays.
"""

import random
import time
import uuid
from datetime import datetime


def process_payment(transaction: dict, risk_level: str) -> dict:
    """
    Simulate UPI payment processing through NPCI.
    
    Key principle: The payment gateway NEVER blocks.
    Risk decisions are made BEFORE this layer (pre-PIN intervention).
    This simulates what happens AFTER the user confirms payment.
    """
    
    # Simulate realistic processing delay (200-500ms)
    processing_time = random.uniform(0.2, 0.5)
    time.sleep(processing_time)
    
    # Generate UPI reference number
    upi_ref = f"UPI{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"
    
    # Simulate success/failure rates (realistic UPI)
    # Real UPI has ~96% success rate
    # We slightly reduce success for HIGH risk (simulating bank-side checks)
    if risk_level in ("LOW", "MEDIUM"):
        success_rate = 0.96
    elif risk_level == "HIGH":
        success_rate = 0.90  # Banks may have their own checks
    else:  # CRITICAL
        success_rate = 0.85
    
    is_success = random.random() < success_rate
    
    if is_success:
        return {
            "status": "SUCCESS",
            "upi_reference": upi_ref,
            "message": "Payment processed successfully",
            "processing_time_ms": round(processing_time * 1000, 2),
            "timestamp": datetime.now().isoformat(),
            "bank_response_code": "00",  # Standard success code
        }
    else:
        # Simulate various failure reasons
        failure_reasons = [
            ("U30", "Debit has not been posted. Beneficiary bank may or may not have credited."),
            ("U16", "Risk threshold exceeded at beneficiary bank"),
            ("U28", "Unable to process. Beneficiary bank not available"),
            ("U09", "Transaction timeout at NPCI"),
        ]
        code, message = random.choice(failure_reasons)
        
        return {
            "status": "FAILED",
            "upi_reference": upi_ref,
            "message": message,
            "processing_time_ms": round(processing_time * 1000, 2),
            "timestamp": datetime.now().isoformat(),
            "bank_response_code": code,
        }
