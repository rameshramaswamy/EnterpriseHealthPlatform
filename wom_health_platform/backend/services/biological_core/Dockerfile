FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install -r backend/services/biological_core/requirements.txt
CMD ["uvicorn", "backend.services.biological_core.app.main:app", "--host", "0.0.0.0", "--port", "8002"]