import requests
import json
import time

URL = "http://localhost:8004/chat/stream"

def test_stream(query):
    payload = {"user_id": "test_ent_user", "message": query}
    start = time.time()
    
    print(f"\n--- Asking: '{query}' ---")
    with requests.post(URL, json=payload, stream=True) as r:
        full_text = ""
        for line in r.iter_lines():
            if line:
                decoded = line.decode('utf-8').replace("data: ", "")
                if decoded != "[DONE]":
                    try:
                        data = json.loads(decoded)
                        if data['type'] == 'token':
                            full_text += data['content']
                    except: pass
                    
    duration = time.time() - start
    print(f"⏱️ Duration: {duration:.2f}s")
    return full_text, duration

def run_test():
    query = "Is 35 days a long cycle?"
    
    # 1. First Call (Cache Miss)
    print("1️⃣ First Call (Should hit OpenAI)...")
    ans1, time1 = test_stream(query)
    
    # 2. Second Call (Cache Hit)
    print("2️⃣ Second Call (Should hit Cache)...")
    ans2, time2 = test_stream(query)
    
    if time2 < time1 * 0.5:
        print("✅ Semantic Cache working (Latencies dropped significantly)")
    else:
        print("⚠️ Cache might be disabled (Redis missing?)")

if __name__ == "__main__":
    run_test()