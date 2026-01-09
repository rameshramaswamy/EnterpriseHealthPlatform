import os
import sys
from pathlib import Path

PROJECT_NAME = "wom_health_platform"

structure = {
    # 1. LLM AGENT SERVICE
    "backend/services/llm_agent/Dockerfile": """FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install -r backend/services/llm_agent/requirements.txt
CMD ["uvicorn", "backend.services.llm_agent.app.main:app", "--host", "0.0.0.0", "--port", "8004"]""",
    
    # Requirements: LangChain, ChromaDB (Vector Store), OpenAI/LiteLLM, Guardrails
    "backend/services/llm_agent/requirements.txt": """fastapi
uvicorn
pydantic
pydantic-settings
langchain
langchain-community
langchain-openai
langgraph
chromadb
tiktoken
nemoguardrails
orjson
requests""",

    # 2. CORE LOGIC
    "backend/services/llm_agent/app/__init__.py": "",
    "backend/services/llm_agent/app/config.py": "# LLM & Vector DB Settings",
    "backend/services/llm_agent/app/schemas.py": "# Chat Request/Response DTOs",
    "backend/services/llm_agent/app/main.py": "# FastAPI Entrypoint",
    "backend/services/llm_agent/app/api.py": "# Chat Endpoints (Streaming)",
    
    # RAG & Knowledge
    "backend/services/llm_agent/core/__init__.py": "",
    "backend/services/llm_agent/core/llm.py": "# Model Wrapper (OpenAI/Azure)",
    "backend/services/llm_agent/core/vector_store.py": "# ChromaDB/Pinecone Wrapper",
    "backend/services/llm_agent/core/rag.py": "# Retrieval Logic",
    "backend/services/llm_agent/core/orchestrator.py": "# LangGraph Agent Logic (The Brain)",
    "backend/services/llm_agent/core/guardrails.py": "# Safety Filters (Input/Output)",
    
    # 3. KNOWLEDGE INGESTION (ETL)
    "backend/services/llm_agent/scripts/__init__.py": "",
    "backend/services/llm_agent/scripts/ingest_guidelines.py": "# Load Clinical Docs into Vector DB",
    "backend/services/llm_agent/data/clinical_docs/acog_guidelines.txt": "ACOG Guideline 1: The normal menstrual cycle ranges from 21 to 45 days. Irregularity is common in the first years after menarche.",

    # 4. TESTS
    "backend/services/llm_agent/tests/__init__.py": "",
    "backend/services/llm_agent/tests/test_rag.py": "",
    "backend/services/llm_agent/tests/test_guardrails.py": "",

    # 5. INFRASTRUCTURE
    "infrastructure/terraform/modules/vector_db/main.tf": "# Managed Pinecone/OpenSearch Resource"
}

def create_structure(root_path: Path, struct: dict):
    for rel_path, content in struct.items():
        parts = rel_path.split('/')
        full_path = root_path.joinpath(*parts)
        
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        if not full_path.exists():
            try:
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"✅ Created: {rel_path}")
            except Exception as e:
                print(f"❌ Failed to create {rel_path}: {e}")
        else:
            print(f"⏩ Skipped (Exists): {rel_path}")

def main():
    root = Path.cwd() / PROJECT_NAME
    
    print(f"🚀 Generating Phase 5 (LLM Agents) Scaffold at: {root}")
    
    if not root.exists():
        print("❌ Project root not found. Please run previous phases first.")
        sys.exit(1)
        
    create_structure(root, structure)
    
    print("\n🎉 Phase 5 Scaffolding Complete.")
    print("👉 Type 'next iteration' to implement the Vector Store and RAG Pipeline.")

if __name__ == "__main__":
    main()