from fastapi import FastAPI
from contextlib import asynccontextmanager
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Histogram, Gauge

from .api import router
from backend.services.ml_inference.models.registry import model_registry

# --- Custom Metrics ---
# 1. Track Model Confidence: If this drops over time, we have Data Drift.
CONFIDENCE_GAUGE = Gauge("ml_model_confidence", "Average confidence of HMM predictions", ["model_version"])
# 2. Track Latency specifically for the inference math (excluding network)
INFERENCE_LATENCY = Histogram("ml_inference_seconds", "Time spent in HMM predict()", ["model_version"])

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🧠 Enterprise ML Service Starting...")
    try:
        model_registry.load_model()
    except Exception as e:
        print(f"⚠️ CRITICAL: Model load failed: {e}")
    yield
    print("🛑 ML Service Shutting Down")

app = FastAPI(
    title="ML Inference Service (HMM)",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)

# Expose /metrics for Prometheus/Grafana
instrumentator = Instrumentator().instrument(app)
instrumentator.expose(app)

@app.get("/health")
def health_check():
    return {
        "status": "ok", 
        "model_loaded": model_registry.is_loaded,
        "version": model_registry.version
    }