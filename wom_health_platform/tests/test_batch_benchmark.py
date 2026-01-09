import requests
import time
from datetime import date
import uuid

URL_SINGLE = "http://localhost:8002/calculate"
URL_BATCH = "http://localhost:8002/calculate/batch"

def generate_payload(n):
    # Generate N random requests
    reqs = {}
    for i in range(n):
        uid = str(uuid.uuid4())
        reqs[uid] = {
            "last_period_start": date.today().isoformat(),
            "avg_cycle_length": 28,
            "avg_period_length": 5
        }
    return reqs

def run_benchmark():
    N = 100 # Simulate 100 users
    payloads = generate_payload(N)
    
    print(f"--- Benchmarking {N} Calculations ---")

    # 1. Sequential (The naive way)
    start = time.time()
    for _, p in payloads.items():
        requests.post(URL_SINGLE, json=p)
    duration_seq = time.time() - start
    print(f"Sequential API Calls: {duration_seq:.4f}s")

    # 2. Batch (The Enterprise way)
    start = time.time()
    batch_payload = {"requests": payloads}
    requests.post(URL_BATCH, json=batch_payload)
    duration_batch = time.time() - start
    print(f"Batch API Call:       {duration_batch:.4f}s")
    
    improvement = duration_seq / duration_batch
    print(f"🚀 Speedup Factor: {improvement:.1f}x")

if __name__ == "__main__":
    run_benchmark()