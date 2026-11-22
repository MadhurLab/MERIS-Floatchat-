FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MERIS_DB_PATH=/var/data/meris.duckdb \
    MERIS_BRIDGE_PATH=/app/backend/engine/bin/meris_json_bridge

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl unzip \
    && rm -rf /var/lib/apt/lists/*

COPY . /app

# DuckDB C API library matching the repository's v1.5.6 header.
RUN mkdir -p /opt/duckdb /app/backend/engine/bin \
    && curl -fsSL https://github.com/duckdb/duckdb/releases/download/v1.5.6/libduckdb-linux-amd64.zip -o /tmp/duckdb.zip \
    && unzip -q /tmp/duckdb.zip -d /opt/duckdb \
    && DUCKDB_LIB="$(find /opt/duckdb -name 'libduckdb.so' -print -quit)" \
    && test -n "$DUCKDB_LIB" \
    && cp "$DUCKDB_LIB" /usr/local/lib/libduckdb.so \
    && ldconfig \
    && rm -rf /tmp/duckdb.zip /opt/duckdb

RUN g++ -std=c++17 -O2 \
    -Ibackend/engine/include \
    -Ithird_party \
    backend/engine/src/bridge/meris_json_bridge.cpp \
    backend/engine/src/database/duckdb_adapter.cpp \
    backend/engine/src/planning/query_planner.cpp \
    backend/engine/src/provenance/provenance.cpp \
    backend/engine/src/result/result.cpp \
    backend/engine/src/validation/validator.cpp \
    -L/usr/local/lib -lduckdb \
    -Wl,-rpath,/usr/local/lib \
    -o backend/engine/bin/meris_json_bridge

RUN pip install --no-cache-dir -r backend/requirements.txt

EXPOSE 10000
CMD ["sh", "-c", "mkdir -p /var/data; if [ ! -f /var/data/meris.duckdb ] && [ -f /app/data/argo/meris.duckdb ]; then cp /app/data/argo/meris.duckdb /var/data/meris.duckdb; fi; exec uvicorn backend.api.src.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
