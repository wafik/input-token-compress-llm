.PHONY: install install-mirror install-active run dev check lint docker-build docker-run clean

HOST ?= 0.0.0.0
PORT ?= 8080
PYTHON ?= 3.12
PYPI_MIRROR ?= https://pypi.tuna.tsinghua.edu.cn/simple
UV_HTTP_TIMEOUT ?= 600
IMAGE ?= llmlingua-token-saver-gateway
HF_CACHE_VOLUME ?= llmlingua-hf-cache

install:
	UV_HTTP_TIMEOUT=$(UV_HTTP_TIMEOUT) uv sync --python $(PYTHON)

install-mirror:
	UV_HTTP_TIMEOUT=$(UV_HTTP_TIMEOUT) uv sync --python $(PYTHON) --index-url $(PYPI_MIRROR)

install-active:
	UV_HTTP_TIMEOUT=$(UV_HTTP_TIMEOUT) uv sync --active

run:
	uv run python run.py

dev:
	uv run uvicorn app.main:app --host $(HOST) --port $(PORT) --reload

check:
	uv run python -m compileall app run.py

lint:
	uv run ruff check app run.py

docker-build:
	docker build -t $(IMAGE) .

docker-run:
	docker run --rm -p $(PORT):8080 --env-file .env -v $(HF_CACHE_VOLUME):/cache/huggingface $(IMAGE)

clean:
	rm -rf .ruff_cache __pycache__ app/__pycache__ app/routes/__pycache__ app/schemas/__pycache__ app/services/__pycache__
