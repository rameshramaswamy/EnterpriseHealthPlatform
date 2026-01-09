from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    ENV: Literal["dev", "prod"] = "dev"
    APP_NAME: str = "IngestionWorker"
    
    # Kafka Settings
    KAFKA_BROKER_URL: str = "localhost:9092"
    KAFKA_TOPIC_WEARABLES: str = "wearable_stream_v1"
    KAFKA_GROUP_ID: str = "datalake_archiver_v1"
    
    # Data Lake (S3/MinIO) Settings
    S3_ENDPOINT_URL: str = "http://localhost:9000" # MinIO
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET_NAME: str = "raw-health-data"
    S3_REGION: str = "us-east-1"

    # Ingestion Tuning
    BATCH_SIZE: int = 500  # Write to S3 after 500 records
    BATCH_INTERVAL_SECONDS: int = 30 # Or every 30 seconds
    COMPRESSION_ENABLED: bool = True
    
    class Config:
        env_file = ".env"

settings = Settings()