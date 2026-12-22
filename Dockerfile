FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY app ./app
COPY scripts ./scripts
COPY blueprints ./blueprints
COPY generators ./generators
COPY alembic ./alembic
COPY alembic.ini ./
COPY curriculum_graph.json ./
COPY caps_nodes_*.json ./
COPY caps_edges_*.json ./
COPY bridge_edges_*.json ./

RUN pip install --upgrade pip && pip install .

# Cloud Run injects PORT (default 8080). Single Uvicorn worker leaves headroom for SYMPY_WORKER_COUNT=2 inside 1 GiB RAM.
EXPOSE 8080
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]