import requests
import time
from datetime import date

URL = "http://localhost:8002/calculate"

def test_cache():
    payload = {
        "last_period_start": date.today().isoformat(),
        "avg_cycle_length": 28,
        "avg_period_length": 5,
        "known_luteal_phase": 12 # Testing the Override
    }
    
    print("--- Testing HTTP ETag Caching ---")
    
    # 1. First Request (Cold)
    start = time.time()
    resp1 = requests.post(URL, json=payload)
    etag = resp1.headers.get("ETag")
    print(f"1. Cold Call: {resp1.status_code} | Time: {time.time() - start:.4f}s | ETag: {etag}")
    
    # 2. Second Request (Warm - with ETag)
    headers = {"If-None-Match": etag}
    start = time.time()
    resp2 = requests.post(URL, json=payload, headers=headers)
    print(f"2. Warm Call: {resp2.status_code} | Time: {time.time() - start:.4f}s")
    
    if resp2.status_code == 304:
        print("✅ HTTP Caching Success (304 Not Modified)")
    else:
        print("❌ Caching Failed")

if __name__ == "__main__":
    test_cache()