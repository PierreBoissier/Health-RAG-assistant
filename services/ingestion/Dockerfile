FROM python:3.11-slim

WORKDIR /app

COPY services/ingestion/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY common/ ./common/
COPY services/ingestion/ ./services/ingestion/

ENV PYTHONPATH=/app
WORKDIR /app/services/ingestion

ENTRYPOINT ["python", "ingest.py"]
