FROM python:3.11-slim

# Generous timeouts and retries: a slow or stalling network should slow the build down, not fail it
ENV PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=120 \
    PIP_RETRIES=10 \
    HF_HUB_DOWNLOAD_TIMEOUT=120 \
    HF_HUB_ETAG_TIMEOUT=60 \
    HF_HOME=/home/app/hf \
    EXPANSIONS_CACHE=/app/cache/expansions_cache.json

# The pip cache lives in a BuildKit cache mount, outside the image: wheels already downloaded survive a failed or repeated build
# CPU-only torch first: the default PyPI wheel pulls CUDA libraries and adds about 2 GB to the image
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt /tmp/requirements.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r /tmp/requirements.txt

# Run as a normal user; the model cache and the index are created by this user, so no chown pass is needed later
RUN useradd --create-home --uid 1000 app && mkdir -p /app/cache /app/storage/uploads_db && chown -R app:app /app
USER app
WORKDIR /app

# Download the models at build time, so the container starts without reaching Hugging Face
RUN python -c "from sentence_transformers import SentenceTransformer, CrossEncoder; \
SentenceTransformer('BAAI/bge-small-en-v1.5'); CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2'); \
from transformers import AutoTokenizer; AutoTokenizer.from_pretrained('sentence-transformers/all-MiniLM-L6-v2')"

# Build the index inside the image (storage/chroma_db). This layer reruns only when the papers or the indexing code change.
COPY --chown=app:app rag/__init__.py rag/config.py ./rag/
COPY --chown=app:app rag/ingest ./rag/ingest
COPY --chown=app:app rag/retrieval/__init__.py rag/retrieval/store.py ./rag/retrieval/
COPY --chown=app:app scripts/__init__.py scripts/build_index.py ./scripts/
COPY --chown=app:app data ./data
RUN python -m scripts.build_index

# The rest of the application package
COPY --chown=app:app rag ./rag

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=90s --retries=3 \
    CMD python -c "import urllib.request, sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4).status == 200 else 1)"

# One worker: the models are loaded once per process, and requests are limited by MAX_CONCURRENT_REQUESTS
CMD ["uvicorn", "rag.api:app", "--host", "0.0.0.0", "--port", "8000"]
