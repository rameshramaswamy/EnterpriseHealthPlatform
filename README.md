
#  Enterprise Women's Health AI Platform


A **Bio-Digital Twin** platform that combines deterministic biological axioms, probabilistic machine learning, and generative AI to provide personalized, medically grounded health insights.

This platform was architected to bridge the gap between **raw physiological signals** (wearables) and **actionable health guidance**, built with a "Hybrid Intelligence" approach that prioritizes safety and explainability.

---

##  High-Level Architecture

The system follows a **Lakehouse + Event-Driven Microservices** architecture, modularized into five distinct logical layers.

```mermaid
graph TD
    User[User / Mobile App] -->|HTTPS/WSS| Gateway[API Gateway / Ingress]
    
    subgraph "Phase 1: Compliance & Identity"
        Gateway --> UserSvc[User Service :8000]
        Gateway --> SymptomSvc[Symptom Service :8001]
        UserSvc --> Postgres[(Postgres DB)]
    end

    subgraph "Phase 2: Biological Core"
        Gateway --> BioEngine[Bio-Deterministic Engine :8002]
        BioEngine --> Cache[(Redis Cache)]
    end

    subgraph "Phase 3: Data Highway"
        Wearables --> Kafka[Redpanda / Kafka]
        Kafka --> Ingest[Ingestion Worker]
        Ingest --> S3[(Data Lake / MinIO)]
        Ingest --> Feast[Feature Store]
    end

    subgraph "Phase 4: Predictive ML"
        Gateway --> MLService[HMM Inference Service :8003]
        MLService --> Registry[Model Registry]
    end

    subgraph "Phase 5: Generative AI"
        Gateway --> LLMAgent[LLM Orchestrator :8004]
        LLMAgent --> VectorDB[(ChromaDB)]
        LLMAgent --> Guardrails[NeMo Guardrails]
        LLMAgent --> OpenAI[LLM Provider]
    end

    LLMAgent -- Tools --> BioEngine
    LLMAgent -- Tools --> Feast
    LLMAgent -- Tools --> MLService
```



##  Tech Stack

| Domain | Technology |
| :--- | :--- |
| **Language** | Python 3.11+ |
| **Framework** | FastAPI (Async), Uvicorn |
| **Databases** | PostgreSQL (Relational), ChromaDB (Vector), Redis (Cache) |
| **Data Eng** | Kafka/Redpanda (Streaming), MinIO/S3 (Lake), Feast (Features) |
| **AI/ML** | LangGraph, OpenAI/Azure, Hmmlearn, Scikit-Learn |
| **Security** | NeMo Guardrails, PII Scrubbing, OAuth2 |
| **Ops** | Docker, Terraform, Prometheus, Grafana |

---

##  Project Structure

```text
wom_health_platform/
├── backend/
│   ├── lib/shared_core/       # Shared Security Kernel (Audit, DB, Auth)
│   ├── services/
│   │   ├── user_svc/          # Phase 1: Identity
│   │   ├── symptom_svc/       # Phase 1: Logging
│   │   ├── biological_core/   # Phase 2: Rules Engine
│   │   ├── ingestion_pipeline/# Phase 3: Kafka Worker
│   │   ├── ml_inference/      # Phase 4: HMM Model
│   │   └── llm_agent/         # Phase 5: Orchestrator
│   └── feature_store/         # Phase 3: Feast Definitions
├── infrastructure/
│   ├── local/                 # Docker Compose
│   └── terraform/             # Cloud Provisioning
└── scripts/                   # Utility scripts
```

---

##  Getting Started (Local Development)

### Prerequisites
*   Python 3.11+
*   Docker & Docker Compose

### 1. Start Infrastructure
Spin up the data layer (Postgres, Redpanda, MinIO, Redis).
```bash
docker-compose -f infrastructure/local/docker-compose.data.yaml up -d
```

### 2. Install Dependencies
It is recommended to create a virtual environment.
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r backend/services/llm_agent/requirements.txt
# (Repeat for other services as needed)
```

### 3. Run Microservices
Each service runs on a distinct port. Open separate terminals:

**Terminal A: User Service (Port 8000)**
```bash
uvicorn backend.services.user_svc.app.main:app --port 8000 --reload
```

**Terminal B: Biological Core (Port 8002)**
```bash
uvicorn backend.services.biological_core.app.main:app --port 8002 --reload
```

**Terminal C: LLM Agent (Port 8004)**
```bash
uvicorn backend.services.llm_agent.app.main:app --port 8004 --reload
```

### 4. Configuration (.env)
Create a `.env` file in the root:
```ini
ENV=dev
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/womhealth
OPENAI_API_KEY=sk-your-key
KAFKA_BROKER_URL=localhost:9092
S3_ENDPOINT_URL=http://localhost:9000
```

---

##  Enterprise Features Implemented

*   **Observability:** All services expose `/metrics` for Prometheus. Structured JSON logs with Correlation IDs.
*   **FinOps:** Token usage tracking for LLM costs.
*   **Security:**
    *   **Egress Filtering:** PII is scrubbed before hitting external LLM APIs.
    *   **Input Validation:** Strict Pydantic schemas prevent tensor attacks.
    *   **Guardrails:** Blocks jailbreaks and off-topic queries.
*   **Performance:**
    *   **Caching:** Semantic (Vector) caching for LLM, LRU caching for Bio engine.
    *   **Concurrency:** Thread-pool offloading for CPU-bound ML tasks.

---

##  Testing

We utilize a mix of Unit, Integration, and Property-based testing.

```bash
# Run Security/Guardrail Tests
python test_security.py

# Run Load/Batch Tests
python test_batch_benchmark.py

# Run RAG Pipeline Verification
python test_rag_pipeline.py
```

---

##  License

Confidential & Proprietary. 
Designed for Enterprise Healthcare deployment.