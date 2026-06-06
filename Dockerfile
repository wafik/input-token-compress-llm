FROM python:3.12-slim AS builder

ARG PIP_INDEX_URL=https://pypi.org/simple
ARG PYTORCH_CPU_INDEX_URL=https://download.pytorch.org/whl/cpu

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_HTTP_TIMEOUT=600 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

RUN pip install --no-cache-dir --timeout 600 --index-url "$PIP_INDEX_URL" uv==0.9.16

COPY requirements-prod.txt ./
RUN uv venv \
    && uv pip install --index-url "$PIP_INDEX_URL" filelock fsspec jinja2 networkx setuptools sympy typing-extensions \
    && uv pip install --index-url "$PYTORCH_CPU_INDEX_URL" --no-deps torch \
    && uv pip install --index-url "$PIP_INDEX_URL" -r requirements-prod.txt \
    && find .venv -type d \( -name "__pycache__" -o -name "tests" -o -name "test" \) -exec rm -rf {} + \
    && find .venv -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete \
    && rm -rf /root/.cache /tmp/*


FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/cache/huggingface \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

COPY --from=builder /app/.venv ./.venv
COPY app ./app
COPY run.py ./run.py

EXPOSE 8080

CMD ["python", "run.py"]
