# backend/services/biological_core/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse # <--- Optimization
from .api import router
from prometheus_fastapi_instrumentator import Instrumentator


app = FastAPI(
    title="Biological Core Service",
    description="Deterministic Menstrual Cycle Calculation Engine (ACOG Standards)",
    version="1.0.0",
    default_response_class=ORJSONResponse # <--- Global Optimization
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
Instrumentator().instrument(app).expose(app)

@app.get("/health")
def health_check():
    return {"status": "ok", "engine": "biological_deterministic_v1"}