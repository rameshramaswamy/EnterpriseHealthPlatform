import requests
import time
import random

BASE_URL = "http://localhost:8003"
METRICS_URL = "http://localhost:8003/metrics"

def generate_noisy_readings():
    # Generate data that makes no biological sense (random noise)
    # This should result in Low Confidence predictions
    readings = []
    for i in range(10):
        readings.append({
            "day_index": i,
            "bbt": random.uniform(36.0, 37.0), # Random temp
            "hrv": random.uniform(20.0, 100.0) # Random HRV
        })
    return readings

def run_test():
    print("--- Simulating Data Drift ---")
    
    # 1. Send 50 "Bad" requests
    for _ in range(50):
        payload = {
            "user_id": "drift_user",
            "cycle_id": "drift_cycle",
            "readings": generate_noisy_readings()
        }
        requests.post(f"{BASE_URL}/predict", json=payload)
    
    print("Sent 50 noisy requests.")
    
    # 2. Check Metrics
    resp = requests.get(METRICS_URL)
    lines = resp.text.split('\n')
    
    # Parse the Gauge
    gauge_val = None
    for line in lines:
        if line.startswith("ml_model_confidence"):
            # Format: ml_model_confidence{model_version="v1.0.0"} 0.45
            parts = line.split(' ')
            if len(parts) == 2:
                gauge_val = float(parts[1])
                
    if gauge_val is not None:
        print(f"✅ Metric Scraped: ml_model_confidence = {gauge_val:.4f}")
        if gauge_val < 0.6:
            print("🚨 DRIFT DETECTED! Average confidence is suspiciously low.")
        else:
            print("⚠️ Confidence normal (or model is hallucinating).")
    else:
        print("❌ Could not find ml_model_confidence metric.")

if __name__ == "__main__":
    run_test()