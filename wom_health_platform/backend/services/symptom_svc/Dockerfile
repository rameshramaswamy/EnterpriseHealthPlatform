FROM python:3.11-slim
WORKDIR /app
COPY . /app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]