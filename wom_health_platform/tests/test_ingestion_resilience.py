import json
import time
from kafka import KafkaProducer
from datetime import datetime, timezone

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)
TOPIC = "wearable_stream_v1"

def send_poison_pill():
    print("--- Testing Resilience ---")
    
    # 1. Good Message
    good = {
        "user_id": "u1", 
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": {"heart_rate": 70}
    }
    producer.send(TOPIC, good)
    print("1. Sent Good Message")
    
    # 2. Bad Schema (Negative HRV) -> Should go to DLQ
    bad_logic = {
        "user_id": "u1",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": {"hrv": -50}
    }
    producer.send(TOPIC, bad_logic)
    print("2. Sent Logic Error (Negative HRV)")
    
    # 3. Malformed JSON -> Should go to DLQ
    # We use raw producer to send bytes that aren't JSON
    producer.send(TOPIC, b"THIS IS NOT JSON")
    print("3. Sent Malformed Bytes")
    
    producer.flush()

if __name__ == "__main__":
    send_poison_pill()