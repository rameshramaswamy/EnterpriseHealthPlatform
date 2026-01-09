import json
import time
import gzip
import boto3
from kafka import KafkaProducer

# AWS/MinIO Config
s3 = boto3.client("s3", endpoint_url="http://localhost:9000", aws_access_key_id="minioadmin", aws_secret_access_key="minioadmin")
producer = KafkaProducer(bootstrap_servers='localhost:9092')
TOPIC = "wearable_stream_v1"

def run_test():
    print("--- Testing Batch Ingestion (NDJSON + Gzip) ---")
    
    # 1. Clear Bucket (Optional, be careful)
    # ...
    
    # 2. Send 550 messages (Batch size is 500)
    print("Generating 550 events...")
    for i in range(550):
        payload = json.dumps({
            "user_id": f"u_{i}", 
            "timestamp": "2024-01-01T12:00:00Z",
            "metrics": {"heart_rate": 60 + (i%20)}
        }).encode('utf-8')
        producer.send(TOPIC, payload)
    producer.flush()
    
    print("Messages sent. Waiting for flush (approx 5s)...")
    time.sleep(5) 
    
    # 3. Check S3
    objects = s3.list_objects_v2(Bucket="raw-health-data", Prefix="raw/wearables")
    
    if 'Contents' in objects:
        files = objects['Contents']
        print(f"✅ Found {len(files)} files in S3 (Should be small number, e.g. 1 or 2)")
        
        # Download and Inspect
        key = files[0]['Key']
        obj = s3.get_object(Bucket="raw-health-data", Key=key)
        
        # Decompress
        with gzip.GzipFile(fileobj=obj['Body']) as gz:
            content = gz.read().decode('utf-8')
            lines = content.strip().split('\n')
            print(f"✅ First file contains {len(lines)} records (NDJSON format)")
            print(f"   Sample: {lines[0]}")
    else:
        print("❌ No files found in S3 yet.")

if __name__ == "__main__":
    run_test()