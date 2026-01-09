import numpy as np
import os
import mlflow
from backend.services.ml_inference.training.synthetic_data import generate_dataset
from backend.services.ml_inference.models.hmm_core import CycleHMM

# Setup Local Artifact Store
MODEL_DIR = "backend/services/ml_inference/models/artifacts"
os.makedirs(MODEL_DIR, exist_ok=True)
MODEL_PATH = os.path.join(MODEL_DIR, "cycle_hmm_v1.pkl")

def train_and_evaluate():
    print("🧪 Generative AI: Creating Synthetic Physiology Data...")
    df = generate_dataset(num_cycles=500)
    
    # Prepare Features: [BBT, HRV]
    X = df[["bbt", "hrv"]].values
    
    # Lengths: HMM needs to know where one cycle ends and next begins
    lengths = df.groupby("cycle_id").size().values
    
    print(f"🧠 Training HMM on {len(df)} days of data...")
    
    model = CycleHMM(n_components=4)
    model.train(X, lengths)
    
    # Evaluate
    print("🔎 Evaluating Model...")
    hidden_states = model.predict(X)
    
    # Calculate Accuracy against Ground Truth (State column)
    # Note: State mapping might drift (e.g., Model State 0 might become State 1).
    # In a real pipeline, we'd align them. For now, we trust the priors.
    accuracy = np.mean(hidden_states == df["state"].values)
    print(f"✅ Training Accuracy (vs Synthetic Ground Truth): {accuracy:.2%}")
    
    # Save
    print(f"💾 Saving model to {MODEL_PATH}")
    model.save(MODEL_PATH)
    
    # (Optional) Log to MLflow
    # mlflow.log_metric("accuracy", accuracy)
    # mlflow.sklearn.log_model(model.model, "hmm_model")

if __name__ == "__main__":
    train_and_evaluate()