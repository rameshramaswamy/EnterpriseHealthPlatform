from typing import List
import numpy as np
import logging
import time
import threading
import queue
import orjson
from backend.services.ml_inference.app.schemas import DailyReading, InferenceRequest, InferenceResponse, STATE_MAP
from backend.services.ml_inference.models.registry import model_registry
from backend.services.ml_inference.app.main import CONFIDENCE_GAUGE, INFERENCE_LATENCY
from cachetools import TTLCache

# Setup Async Shadow Logger
class AsyncShadowLogger:
    def __init__(self, filename="shadow_inference.jsonl"):
        self.queue = queue.Queue()
        self.filename = filename
        self.worker = threading.Thread(target=self._writer, daemon=True)
        self.worker.start()
    
    def log(self, data: dict):
        self.queue.put(data)
    
    def _writer(self):
        while True:
            item = self.queue.get()
            try:
                with open(self.filename, "ab") as f:
                    f.write(orjson.dumps(item) + b"\n")
            except Exception as e:
                print(f"Shadow Log Error: {e}")
            finally:
                self.queue.task_done()

shadow_logger = AsyncShadowLogger()


prediction_cache = TTLCache(maxsize=1000, ttl=3600)

def _generate_cache_key(request: InferenceRequest) -> str:
    """
    Create a deterministic hash of the input data.
    """
    # We only care about the readings for the hash, not the user_id (if data is same, result is same)
    data_str = f"{request.cycle_id}"
    for r in request.readings:
        data_str += f"{r.day_index}:{r.bbt}:{r.hrv}|"
    return hashlib.md5(data_str.encode()).hexdigest()

def _compute_hmm_sync(X: np.ndarray):
    """
    The CPU-heavy math function.
    """
    # 1. Run Inference
    hidden_states = model_registry.predict(X)
    all_probs = model_registry.predict_proba(X)
    
    current_state_idx = hidden_states[-1]
    current_probs = all_probs[-1]
    confidence = float(np.max(current_probs))
    
    return current_state_idx, current_probs, confidence

def _normalize_readings(readings: List[DailyReading]) -> List[DailyReading]:
    """
    Smart Normalization:
    1. Detects Fahrenheit usage (Temp > 90).
    2. Auto-converts to Celsius.
    """
    normalized = []
    for r in readings:
        bbt = r.bbt
        # Heuristic: Human body temp in C is ~36-37. In F it's ~97-99.
        # If temp is > 50, it's definitely Fahrenheit (or they are boiling).
        if bbt > 50.0:
            # Convert F to C
            bbt = (bbt - 32) * 5.0/9.0
        
        # Clamp extreme biological outliers (Sanity Guardrails)
        # Force range 35.0 - 42.0
        bbt = max(35.0, min(bbt, 42.0))
        
        normalized.append(DailyReading(day_index=r.day_index, bbt=bbt, hrv=r.hrv))
    return normalized

async def run_inference(request: InferenceRequest) -> InferenceResponse:
    start_time = time.time()
    
    # OPTIMIZATION: Normalize Data before Cache Check or Inference
    # This ensures "98.6 F" and "37.0 C" hit the same cache key!
    request.readings = _normalize_readings(request.readings)

    # 1. Check Cache
    cache_key = _generate_cache_key(request)
    if cache_key in prediction_cache:
        # HIT! Return instantly.
        return prediction_cache[cache_key]

    # 2. Data Transformation
    if len(request.readings) < 2:
        raise ValueError("Insufficient data points. Need at least 2 readings.")
        
    sorted_readings = sorted(request.readings, key=lambda x: x.day_index)
    X = np.array([[r.bbt, r.hrv] for r in sorted_readings])
    
    # 3. Non-Blocking Execution
    try:
        # OPTIMIZATION: Run CPU-bound math in a thread pool
        # This keeps the FastAPI Event Loop free to accept new connections
        with INFERENCE_LATENCY.labels(model_version=model_registry.version).time():
            current_state_idx, current_probs, confidence = await asyncio.to_thread(_compute_hmm_sync, X)

    except ValueError as ve:
        raise ValueError(f"Numerical instability: {ve}")

    # 4. Update Metrics
    CONFIDENCE_GAUGE.labels(model_version=model_registry.version).set(confidence)

    # 5. Build Response
    response = InferenceResponse(
        current_state=STATE_MAP[current_state_idx],
        confidence=confidence,
        state_probabilities={
            STATE_MAP[i].value: float(prob) 
            for i, prob in enumerate(current_probs)
        },
        model_version=model_registry.version
    )
    
    # 6. Save to Cache
    prediction_cache[cache_key] = response
    
    # 4. Async Shadow Logging
    shadow_logger.log({
        "timestamp": time.time(),
        "user_id": request.user_id,
        "cycle_id": request.cycle_id,
        "input_length": len(X),
        "prediction": response.current_state,
        "confidence": response.confidence,
        "probs": response.state_probabilities,
        "latency": time.time() - start_time
    })
    
    return response