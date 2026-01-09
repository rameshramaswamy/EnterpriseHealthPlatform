import pandas as pd
import random
from datetime import datetime, timedelta, timezone
import os
from subprocess import check_call
import numpy as np

os.makedirs("backend/feature_store/data", exist_ok=True)

def generate_synthetic_offline_data():
    print("⚙️  Running ETL with Data Quality Checks...")
    
    # ... (Same generation logic as before) ...
    users = ["user_123_uuid", "user_456_uuid", "user_789_uuid"]
    data = []
    now = datetime.now(timezone.utc)
    for i in range(10):
        ts = now - timedelta(days=i)
        for u in users:
            data.append({
                "user_id": u,
                "event_timestamp": ts,
                "created_timestamp": ts,
                "daily_steps": random.randint(3000, 15000),
                "avg_hrv": random.uniform(30.0, 80.0),
                "avg_temp": random.uniform(36.1, 37.2),
                "sleep_hours": random.uniform(5.0, 9.0)
            })
            
    df = pd.DataFrame(data)
    
    # --- Enterprise Optimization: Data Quality Gates ---
    
    # 1. Drop Duplicates
    df.drop_duplicates(subset=["user_id", "event_timestamp"], inplace=True)
    
    # 2. Handle Nulls (Imputation)
    # If sleep is missing, assume average or 0.
    df["sleep_hours"] = df["sleep_hours"].fillna(7.0)
    
    # 3. Outlier Removal (Sanity Check)
    # Remove rows where heart rate > 200 (impossible daily average) if column existed
    # df = df[df['avg_hrv'] < 150]

    # Save
    save_path = "backend/feature_store/data/activity_stats.parquet"
    df.to_parquet(save_path, compression="snappy") # Compress for storage
    print(f"✅ ETL Success: {len(df)} rows written to {save_path}")

def materialize_features():
    print("🚀 Materializing Features...")
    check_call(["feast", "apply"], cwd="backend/feature_store")
    check_call(["feast", "materialize-incremental", datetime.now().isoformat()], cwd="backend/feature_store")

if __name__ == "__main__":
    generate_synthetic_offline_data()
    materialize_features()