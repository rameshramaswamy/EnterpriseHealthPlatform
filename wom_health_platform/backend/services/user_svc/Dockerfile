# backend/services/user_svc/Dockerfile

# --- Stage 1: Builder ---
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies (gcc, libpq, etc)
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install dependencies
COPY backend/services/user_svc/requirements.txt .
# Install shared core dependencies (since it's a local lib)
# We assume requirements.txt includes the libs needed for shared_core
RUN pip install --no-cache-dir -r requirements.txt

# --- Stage 2: Runner ---
FROM python:3.11-slim as runner

WORKDIR /app

# Install runtime libs only
RUN apt-get update && apt-get install -y \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Copy venv from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy Code
# We need to copy the shared library AND the service code
# Docker context must be the Project Root
COPY backend/lib /app/backend/lib
COPY backend/services/user_svc /app/backend/services/user_svc

# Create a non-root user
RUN useradd -m appuser
USER appuser

# Environment variables
ENV PYTHONPATH=/app

# Command
CMD ["uvicorn", "backend.services.user_svc.app.main:app", "--host", "0.0.0.0", "--port", "8000"]