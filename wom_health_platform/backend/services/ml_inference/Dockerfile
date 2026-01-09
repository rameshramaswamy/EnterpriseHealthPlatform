FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install -r backend/services/ml_inference/requirements.txt
CMD ["uvicorn", "backend.services.ml_inference.app.main:app", "--host", "0.0.0.0", "--port", "8003"]