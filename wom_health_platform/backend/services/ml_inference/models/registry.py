import os
import time
import joblib
import logging
from circuitbreaker import circuit # Decorator
from typing import Optional
from backend.services.ml_inference.models.hmm_core import CycleHMM
import threading
logger = logging.getLogger("ml_registry")



class ModelRegistry:
    _instance = None
    
    def __init__(self):
        self._model: Optional[CycleHMM] = None
        self._version: str = "unloaded"
        self._is_loaded: bool = False
        self._lock = threading.RLock()


    def reload_model(self, model_path: str = "backend/services/ml_inference/models/artifacts/cycle_hmm_v1.pkl") -> bool:
        """
        Hot-Swap the model in memory safely.
        """
        logger.info(f"♻️ Triggering Hot Reload from: {model_path}")
        
        if not os.path.exists(model_path):
            logger.error("New model artifact not found.")
            return False

        try:
            # 1. Load to temporary variable first (Don't touch live model yet)
            new_artifact = joblib.load(model_path)
            new_model = None
            
            if isinstance(new_artifact, CycleHMM):
                new_model = new_artifact
            else:
                wrapper = CycleHMM(n_components=4)
                wrapper.model = new_artifact
                new_model = wrapper
            
            # 2. Atomic Swap
            with self._lock:
                self._model = new_model
                self._version = f"v1.{int(time.time())}" # Timestamp versioning
                self._is_loaded = True
            
            logger.info(f"✅ Hot Swap Complete. New Version: {self._version}")
            return True
            
        except Exception as e:
            logger.critical(f"❌ Hot Reload Failed: {e}")
            return False
        
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = ModelRegistry()
        return cls._instance

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    @property
    def version(self) -> str:
        return self._version

    def load_model(self, model_path: str = "backend/services/ml_inference/models/artifacts/cycle_hmm_v1.pkl"):
        """
        Enterprise Loader:
        1. Checks path.
        2. Validates artifact integrity.
        3. Updates state atomically.
        """
        logger.info(f"Attempting to load model from: {model_path}")
        
        if not os.path.exists(model_path):
            # In real enterprise, this would fetch from S3 / MLflow Tracking Server
            msg = f"Model artifact not found at {model_path}. Ensure training pipeline has run."
            logger.critical(msg)
            raise FileNotFoundError(msg)
        
        try:
            # Load artifact
            loaded_artifact = joblib.load(model_path)
            
            # Handle both raw model and wrapper cases
            if isinstance(loaded_artifact, CycleHMM):
                self._model = loaded_artifact
            else:
                # Wrap raw hmmlearn model if needed
                wrapper = CycleHMM(n_components=4)
                wrapper.model = loaded_artifact
                self._model = wrapper
            
            # Extract version metadata if available (simulated here)
            self._version = "v1.0.0" 
            self._is_loaded = True
            
            logger.info(f"✅ HMM Model {self._version} loaded into memory.")
            
        except Exception as e:
            self._is_loaded = False
            logger.critical(f"❌ Corrupt model artifact: {e}")
            raise RuntimeError(f"Model load failure: {e}")
    
    @circuit(failure_threshold=5, recovery_timeout=30)
    def predict(self, X):
        self._ensure_loaded()
        return self._model.predict(X)
    
    @circuit(failure_threshold=5, recovery_timeout=30)
    def predict_proba(self, X):
        self._ensure_loaded()
        return self._model.predict_proba(X)
        
    def _ensure_loaded(self):
        if not self._is_loaded:
            raise RuntimeError("Model is not loaded. Call load_model() first.")

model_registry = ModelRegistry.get_instance()