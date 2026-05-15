# syntax=docker/dockerfile:1

# Stage 1: Install dependencies
FROM python:3.12-slim AS deps
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/

COPY mcp-server/pyproject.toml /app/mcp-server/
RUN pip install --break-system-packages -e /app/mcp-server

COPY memex-api/requirements.txt /app/memex-api/requirements.txt
RUN pip install --break-system-packages -r /app/memex-api/requirements.txt

# Stage 2: Production image
FROM python:3.12-slim AS production

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/ \
    && addgroup --system --gid 1001 appgroup \
    && adduser --system --uid 1001 --gid 1001 appuser

COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin
COPY mcp-server /app/mcp-server
COPY memex-api /app/memex-api

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/mcp-server:/app
ENV MEMEX_API_PORT=8080
ENV NODE_ENV=production

USER appuser

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

CMD ["uvicorn", "memex-api.main:app", "--host", "0.0.0.0", "--port", "8080"]