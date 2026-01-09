# backend/lib/shared_core/config.py
from pydantic_settings import BaseSettings
from typing import Literal, Optional
import os

class Settings(BaseSettings):
    # --- Infrastructure ---
    APP_NAME: str = "WomHealthPlatform"
    ENV: Literal["dev", "test", "prod"] = "dev"
    
    # --- Database (Production: SSL is mandatory) ---
    DATABASE_URL: str
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_RECYCLE: int = 1800  # Recycle connections every 30 mins
    
    # --- Security ---
    # In Prod, these MUST be loaded from Vault/Secrets Manager/Env
    # No default values allowed for keys in production logic
    JWT_SECRET_KEY: str 
    JWT_ALGORITHM: str = "HS256" # Or "RS256" for asymmetric
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # --- CORS & Hosts ---
    ALLOWED_HOSTS: str = "*" # Comma separated list
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Lazy loading: Only instantiate when imported
settings = Settings()