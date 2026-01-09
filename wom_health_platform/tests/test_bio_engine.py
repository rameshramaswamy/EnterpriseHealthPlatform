import requests
import json
from datetime import date, timedelta

BASE_URL = "http://localhost:8002"

def run_test():
    print("--- Testing Biological Core Engine ---")
    
    # 1. Setup Data: A standard 28-day cycle, Period started 10 days ago
    today = date.today()
    last_period = today - timedelta(days=10)
    
    payload = {
        "last_period_start": last_period.isoformat(),
        "avg_cycle_length": 28,
        "avg_period_length": 5,
        "cycle_variability": 1.2
    }
    
    print(f"INPUT: Period Started: {last_period}, Cycle: 28 days")

    # 2. Call /calculate
    try:
        resp = requests.post(f"{BASE_URL}/calculate", json=payload)
        resp.raise_for_status()
        data = resp.json()
        
        # Validation Logic
        print("\n[Calculation Result]")
        print(f"✅ Next Period: {data['predicted_next_period']}")
        print(f"✅ Ovulation:   {data['ovulation_date']}")
        print(f"✅ Confidence:  {data['confidence']}")
        
        # Verify Axiom: Ovulation should be exactly 14 days before next period
        next_p = date.fromisoformat(data['predicted_next_period'])
        ovu = date.fromisoformat(data['ovulation_date'])
        diff = (next_p - ovu).days
        
        if diff == 14:
            print("✅ ACOG Axiom Verified: Luteal Phase is 14 days.")
        else:
            print(f"❌ Axiom Failed: Luteal Phase calculated as {diff} days.")
            
    except Exception as e:
        print(f"❌ Calculation Request Failed: {e}")
        return

    # 3. Call /alerts (Simulation: What if today was 2 days before next period?)
    future_date = next_p - timedelta(days=2)
    print(f"\n[Alert Simulation] Date: {future_date}")
    
    try:
        resp = requests.post(
            f"{BASE_URL}/alerts", 
            json=payload, 
            params={"target_date": future_date.isoformat()}
        )
        data = resp.json()
        
        alerts = data['alerts']
        if alerts and any("Period Coming Soon" in a['title'] for a in alerts):
            print("✅ Alert System Verified: 'Period Coming Soon' alert triggered.")
        else:
            print("❌ Alert System Failed.")
            print(json.dumps(alerts, indent=2))
            
    except Exception as e:
        print(f"❌ Alert Request Failed: {e}")

if __name__ == "__main__":
    print("⚠️  Ensure 'uvicorn backend.services.biological_core.app.main:app --port 8002' is running!")
    run_test()