import requests
import sys

# Assume the service will run on localhost:8000
BASE_URL = "http://localhost:8000"

def run_test():
    email = "jane.doe@example.com"
    password = "securePassword123!"

    print(f"--- 1. Testing Registration ({email}) ---")
    payload = {
        "email": email,
        "password": password,
        "full_name": "Jane Doe",
        "health_goal": "conception"
    }
    try:
        resp = requests.post(f"{BASE_URL}/register", json=payload)
        if resp.status_code == 200:
            print("✅ Registration Success:", resp.json())
        elif resp.status_code == 400 and "EMAIL_EXISTS" in resp.text:
            print("⚠️ User already exists (Skipping registration)")
        else:
            print("❌ Registration Failed:", resp.text)
            sys.exit(1)
    except Exception as e:
        print(f"❌ Connection Error. Is the server running? {e}")
        sys.exit(1)

    print("\n--- 2. Testing Login ---")
    login_payload = {"email": email, "password": password}
    resp = requests.post(f"{BASE_URL}/token", json=login_payload)
    
    if resp.status_code != 200:
        print("❌ Login Failed:", resp.text)
        sys.exit(1)
        
    token_data = resp.json()
    token = token_data["access_token"]
    print(f"✅ Login Success. Token: {token[:15]}...")

    print("\n--- 3. Testing Protected Route (/me) ---")
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/me", headers=headers)
    
    if resp.status_code == 200:
        data = resp.json()
        print(f"✅ Protected Data Retrieved. User ID: {data['id']}")
        print(f"   Health Goal: {data['health_goal']}")
    else:
        print("❌ Access Denied:", resp.text)

if __name__ == "__main__":
    print("⚠️  Ensure 'uvicorn backend.services.user_svc.app.main:app --reload' is running in another terminal!")
    run_test()