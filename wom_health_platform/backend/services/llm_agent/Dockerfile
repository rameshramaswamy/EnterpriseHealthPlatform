FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install -r backend/services/llm_agent/requirements.txt
CMD ["uvicorn", "backend.services.llm_agent.app.main:app", "--host", "0.0.0.0", "--port", "8004"]