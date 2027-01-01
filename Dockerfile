FROM python:3.15-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    METADATA_SNIFFER_HOST=0.0.0.0 \
    METADATA_SNIFFER_PORT=8000 \
    METADATA_SNIFFER_OUTPUT_DIR=/data/output

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /data/output \
    && chown -R appuser:appuser /data

COPY pyproject.toml README.md ./
COPY src ./src

RUN pip install --no-cache-dir .

USER appuser
EXPOSE 8000
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz')"

CMD ["metadata-sniffer", "serve", "--host", "0.0.0.0", "--port", "8000", "--no-browser"]
