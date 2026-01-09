from fastapi import FastAPI
from backend.lib.shared_core.db import engine, Base
from backend.lib.shared_core.config import settings
from .api import router

# Create Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Symptom Service", version="1.0.0")

app.include_router(router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "symptom_svc"}