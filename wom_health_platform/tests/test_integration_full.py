import requests
import sys
from datetime import datetime

# Assuming default ports for local dev
USER_SVC_URL = "http://localhost:8000"
SYMPTOM_SVC_URL = "http://localhost:8001"

def run_test():
    email = "test.patient@example.com"
    password = "StrongPassword123!"

    print("--- 1. Login to User Service ---")
    # We attempt login. If fail, we register.
    login_payload = {"email": email, "password": password}
    resp = requests.post(f"{USER_SVC_URL}/token", json=login_payload)
    
    if resp.status_code == 401:
        print("   User not found, registering...")
        reg_payload = {"email": email, "password": password, "full_name": "Test Patient"}
        requests.post(f"{USER_SVC_URL}/register", json=reg_payload)
        # Retry login
        resp = requests.post(f"{USER_SVC_URL}/token", json=login_payload)

    if resp.status_code != 200:
        print("❌ Login failed completely.")
        sys.exit(1)
        
    token = resp.json()["access_token"]
    print(f"✅ Authenticated. Token: {token[:10]}...")

    print("\n--- 2. Log a Symptom (Symptom Service) ---")
    headers = {"Authorization": f"Bearer {token}"}
    log_payload = {
        "timestamp": datetime.now().isoformat(),
        "category": "temperature",
        "key": "bbt_celsius",
        "value": "36.8",
        "notes": "Felt a bit warm"
    }
    
    resp = requests.post(f"{SYMPTOM_SVC_URL}/logs", json=log_payload, headers=headers)
    if resp.status_code == 200:
        print("✅ Symptom Logged:", resp.json()["id"])
    else:
        print(f"❌ Logging Failed: {resp.text}")
        sys.exit(1)

    print("\n--- 3. Retrieve History (Symptom Service) ---")
    resp = requests.get(f"{SYMPTOM_SVC_URL}/logs", headers=headers)
    data = resp.json()
    print(f"✅ Retrieved {len(data)} logs.")
    print(f"   Latest Value: {data[0]['value']} ({data[0]['key']})")

if __name__ == "__main__":
    print("⚠️  Ensure BOTH services are running on ports 8000 and 8001")
    run_test()