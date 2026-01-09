# backend/services/user_svc/app/main.py (Same logic applies to symptom_svc)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.lib.shared_core.db import engine, Base
from backend.lib.shared_core.config import settings
from backend.lib.shared_core.middleware import AuditMiddleware
from .api import router
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from backend.lib.shared_core.limiter import limiter
from backend.lib.shared_core.exceptions import AppError, app_exception_handler

from contextlib import asynccontextmanager
from backend.lib.shared_core.db import engine

# Database Migration (Ideally move this to a separate k8s job in Prod)
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Startup ---
    print("🚀 Application starting up...")
    # (Optional) Warm up DB pool here
    
    yield
    
    # --- Shutdown ---
    print("🛑 Application shutting down...")
    # Dispose of the Async Engine connections gracefully
    await engine.dispose()
    print("✅ Database connections closed.")

app = FastAPI(
    title=f"{settings.APP_NAME} - User Service", 
    version="1.0.0",
    lifespan=lifespan 
)

# 1. Security Middleware (CORS)
# Parse comma-separated string from config
origins = [origin.strip() for origin in settings.ALLOWED_HOSTS.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Audit/Tracing Middleware
app.add_middleware(AuditMiddleware)

app.include_router(router)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_exception_handler(AppError, app_exception_handler)

@app.get("/health")
def health_check():
    # In Prod, check DB connection here for "Deep Health"
    return {"status": "ok", "env": settings.ENV}