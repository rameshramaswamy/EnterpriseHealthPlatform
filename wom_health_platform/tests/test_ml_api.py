import requests
import json
import random

BASE_URL = "http://localhost:8003"

def generate_fake_readings(days=14):
    """
    Generate a sequence that looks like the Follicular phase (Low Temp, High HRV)
    """
    readings = []
    for i in range(days):
        readings.append({
            "day_index": i,
            "bbt": 36.4 + random.uniform(-0.1, 0.1), # Low temp
            "hrv": 60.0 + random.uniform(-5, 5)      # High HRV
        })
    return readings

def run_test():
    print("--- Testing ML Inference API ---")
    
    payload = {
        "user_id": "test_user_ml",
        "cycle_id": "cycle_001",
        "readings": generate_fake_readings(14)
    }
    
    try:
        resp = requests.post(f"{BASE_URL}/predict", json=payload)
        resp.raise_for_status()
        data = resp.json()
        
        print("\n[Inference Result]")
        print(f"✅ Current State: {data['current_state']}")
        print(f"✅ Confidence:    {data['confidence']:.2%}")
        print("✅ Probabilities:")
        print(json.dumps(data['state_probabilities'], indent=2))
        
        # Validation
        if data['current_state'] in ["MENSTRUAL", "FOLLICULAR"]:
            print("\n✅ Logic Check Passed: Low Temp inputs resulted in Early Cycle Phase.")
        else:
            print("\n⚠️ Logic Check Warning: Unexpected state for these inputs (Model might need more training).")
            
    except Exception as e:
        print(f"❌ API Request Failed: {e}")

if __name__ == "__main__":
    print("⚠️  Ensure 'uvicorn backend.services.ml_inference.app.main:app --port 8003' is running!")
    run_test()