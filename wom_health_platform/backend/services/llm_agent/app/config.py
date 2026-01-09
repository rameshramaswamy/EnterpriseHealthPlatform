from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    ENV: Literal["dev", "prod"] = "dev"
    
    # AI Provider
    OPENAI_API_KEY: str = "sk-placeholder-key" 
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # Vector DB
    VECTOR_DB_PATH: str = "./backend/services/llm_agent/data/chroma_db"
    COLLECTION_NAME: str = "clinical_guidelines"

    class Config:
        env_file = ".env"

settings = Settings()