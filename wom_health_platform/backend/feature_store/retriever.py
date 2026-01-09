from feast import FeatureStore
import pandas as pd
from typing import Dict, Any

class FeatureRetriever:
    def __init__(self, repo_path="backend/feature_store"):
        self.store = FeatureStore(repo_path=repo_path)

    def get_user_context(self, user_id: str) -> Dict[str, Any]:
        """
        Fetches the latest known features for a user from the Online Store.
        Used by the LLM/Prediction Engine to understand User Context.
        """
        feature_refs = [
            "activity_daily_stats:daily_steps",
            "activity_daily_stats:avg_hrv",
            "activity_daily_stats:avg_temp",
            "activity_daily_stats:sleep_hours",
        ]

        response = self.store.get_online_features(
            features=feature_refs,
            entity_rows=[{"user_id": user_id}]
        )
        
        # Convert to dictionary (Feast returns vectors)
        result_dict = response.to_dict()
        
        # Flatten the list response (since we only asked for 1 user)
        context = {
            "user_id": user_id,
            "daily_steps": result_dict["daily_steps"][0],
            "avg_hrv": result_dict["avg_hrv"][0],
            "avg_temp": result_dict["avg_temp"][0],
            "sleep_hours": result_dict["sleep_hours"][0]
        }
        return context

# Test if running directly
if __name__ == "__main__":
    retriever = FeatureRetriever()
    ctx = retriever.get_user_context("user_123_uuid")
    print("\n--- Retrieved Feature Context ---")
    print(ctx)