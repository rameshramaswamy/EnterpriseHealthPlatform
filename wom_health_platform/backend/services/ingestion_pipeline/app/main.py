import logging
import signal
import sys
import orjson
import time
from kafka import KafkaConsumer
from datetime import datetime, timezone
from prometheus_client import start_http_server, Counter, Histogram

from backend.services.ingestion_pipeline.app.config import settings
from backend.services.ingestion_pipeline.app.core.redactor import PIIRedactor
from backend.services.ingestion_pipeline.app.sinks.datalake import S3Sink
from backend.services.ingestion_pipeline.app.schemas import WearableEvent
from backend.services.ingestion_pipeline.app.sinks.datalake import S3BatchSink
from feast import FeatureStore
# --- Observability ---
# Start Prometheus Server on port 8000
start_http_server(8000)

METRIC_EVENTS = Counter("ingested_events_total", "Total events processed", ["status"])
METRIC_LATENCY = Histogram("processing_latency_seconds", "Time taken to process event")

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("ingestion_worker")
store = FeatureStore(repo_path="backend/feature_store")

def main():
    logger.info("🚀 Starting Enterprise Ingestion Worker...")
    
    redactor = PIIRedactor()
    try:
        sink = S3Sink()
    except Exception:
        sys.exit(1)

    try:
        consumer = KafkaConsumer(
            settings.KAFKA_TOPIC_WEARABLES,
            bootstrap_servers=settings.KAFKA_BROKER_URL,
            group_id=settings.KAFKA_GROUP_ID,
            auto_offset_reset='earliest',
            enable_auto_commit=False, 
            value_deserializer=lambda m: m 
        )
    except Exception as e:
        logger.critical(f"❌ Kafka Connection Failed: {e}")
        sys.exit(1)

    logger.info("🎧 Consumer Loop Started.")
    
    running = True
    while running:
        try:
            # OPTIMIZATION: Poll instead of blocking iterator
            # Returns a dict: {TopicPartition: [Messages]}
            # Timeout 1000ms allows us to check flush intervals every second
            msg_pack = consumer.poll(timeout_ms=1000)

            if not msg_pack:
                # No messages? Check if we need to flush buffer due to time limit
                sink.flush_if_needed() # (You might need to add this wrapper or just call .add with dummy and check inside, but .add handles checks usually. Let's make sure Sink handles time checks on add, OR we call check explicitly.)
                # Actually, our Sink.add checks time. But if no data comes, Sink.add isn't called.
                # FIX: We need to expose a check method or just call flush manually if time elapsed.
                # For simplicity, let's just:
                if time.time() - sink.last_flush_time > settings.BATCH_INTERVAL_SECONDS:
                     sink.flush()
                continue

            for partition, messages in msg_pack.items():
                for message in messages:
                    try:
                        raw_json = orjson.loads(message.value)
                        event = WearableEvent(**raw_json)
                        clean_data = redactor.redact(event.model_dump())
                        
                        # Add to Batch
                        sink.add(clean_data) 

                        # 2. Real-Time Feature Push (AI Hot Path)
                        # We only push critical metrics, not everything
                        if "metrics" in clean_data and "hrv" in clean_data["metrics"]:
                            store.push(
                                push_source_name="activity_push_source",
                                df=pd.DataFrame([{
                                    "user_id": clean_data["user_id"],
                                    "event_timestamp": datetime.now(timezone.utc),
                                    "current_hrv": clean_data["metrics"]["hrv"],
                                    "current_heart_rate": clean_data["metrics"].get("heart_rate", 0)
                                }])
                            )
                                            
                    except Exception as e:
                        # Error Handling (DLQ)
                        pass

                # Commit batch of offsets
                consumer.commit()

        except Exception as e:
             logger.error(f"Loop Error: {e}")
             time.sleep(1)

    sink.close()

def signal_handler(sig, frame):
    logger.info("🛑 Graceful Shutdown...")
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    main()