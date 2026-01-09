import json
import time
from kafka import KafkaProducer
from datetime import datetime, timezone

# 1. Connect to Local Kafka
producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

TOPIC = "wearable_stream_v1"

def produce_fake_data():
    print(f"--- Simulating Wearable Data Stream to {TOPIC} ---")
    
    # Payload WITH PII (to test Redaction)
    payload = {
        "user_id": "user_123_uuid",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "device_info": {
            "model": "Apple Watch Series 8",
            "device_serial": "XYZ-999-SECRET" # <--- Should be redacted
        },
        "pii": {
            "email": "jane@example.com" # <--- Should be redacted
        },
        "metrics": {
            "heart_rate": 72,
            "hrv": 45,
            "steps": 120
        }
    }
    
    # Send
    producer.send(TOPIC, payload)
    producer.flush()
    print("✅ Message Sent!")

if __name__ == "__main__":
    produce_fake_data()