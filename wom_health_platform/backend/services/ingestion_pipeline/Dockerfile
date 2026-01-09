FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install -r backend/services/ingestion_pipeline/requirements.txt
CMD ["python", "backend/services/ingestion_pipeline/app/main.py"]