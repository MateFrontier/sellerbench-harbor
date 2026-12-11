FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir pandas==2.2.3 numpy==2.2.3 duckdb==1.2.0

WORKDIR /app
COPY data/ /app/data/
