# LLMLingua Token Saver Gateway

FastAPI gateway untuk mengompresi prompt sebelum dikirim ke LLM utama. Gateway ini memakai LLMLingua-2 dengan model `microsoft/llmlingua-2-xlm-roberta-large-meetingbank` yang cepat dan aman dijalankan di CPU untuk uji coba awal.

## Struktur

```text
app/
  config.py                 # Konfigurasi environment dan default model
  main.py                   # Factory FastAPI dan router registration
  routes/
    health.py               # Endpoint health check
    compression.py          # Endpoint /v1/compress
  schemas/
    compression.py          # Request dan response model
  services/
    compressor.py           # Wrapper PromptCompressor LLMLingua
run.py                      # Entrypoint lokal
pyproject.toml              # Konfigurasi uv project
  requirements.txt            # Dependency alternatif pip lokal
  requirements-prod.txt       # Dependency runtime Docker tanpa dev tools
Makefile                    # Shortcut command
```

## Prasyarat

Install `uv` jika belum tersedia:

```bash
pip install uv
```

## Instalasi

Project ini dipin ke Python `>=3.10,<3.13`. Disarankan pakai Python `3.12` agar wheel ML dependency seperti `torch` dan `transformers` lebih stabil tersedia.

```bash
uv sync
```

Atau lewat Makefile:

```bash
make install
```

Jika download dari PyPI lambat, gunakan mirror:

```bash
make install-mirror
```

Default mirror di Makefile:

```text
https://pypi.tuna.tsinghua.edu.cn/simple
```

Mirror bisa diganti saat menjalankan command:

```bash
make install-mirror PYPI_MIRROR=https://pypi.org/simple
```

Dependency ML seperti `torch` cukup besar. Jika `uv sync` berulang mengunduh paket yang sama, biasanya download sebelumnya timeout sebelum cache selesai. Makefile sudah menaikkan `UV_HTTP_TIMEOUT` ke 600 detik.

Jika terminal sedang berada di virtualenv lain dan muncul warning seperti `VIRTUAL_ENV ... does not match the project environment path .venv`, keluar dulu dari venv aktif:

```bash
deactivate
```

Lalu jalankan ulang:

```bash
make install
```

Atau jika memang ingin memakai venv aktif tersebut:

```bash
make install-active
```

## Menjalankan Server

Mode normal:

```bash
uv run python run.py
```

Atau:

```bash
make run
```

Mode development dengan auto reload:

```bash
make dev
```

Server default berjalan di:

```text
http://localhost:8080
```

## Docker

Docker berguna jika environment lokal sering konflik dengan virtualenv lain atau download dependency besar lebih stabil dilakukan sekali saat build image.

Build image:

```bash
make docker-build
```

Atau dengan Docker Compose:

```bash
docker compose up -d --build
```

Jika download dari PyPI lambat saat build, gunakan mirror:

```bash
docker build \
  --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
  -t llmlingua-token-saver-gateway .
```

Dockerfile menginstal `torch` dari PyTorch CPU index lebih dulu agar build Linux tidak menarik wheel CUDA yang ukurannya beberapa GB.

Jalankan container:

```bash
make docker-run
```

`make docker-run` memakai Docker named volume `llmlingua-hf-cache` untuk cache Hugging Face, jadi model tidak diunduh ulang setiap container restart.
Compose juga memakai volume yang sama untuk cache Hugging Face.

Atau tanpa Makefile:

```bash
docker build -t llmlingua-token-saver-gateway .
docker run --rm -p 8080:8080 --env-file .env -v llmlingua-hf-cache:/cache/huggingface llmlingua-token-saver-gateway
```

Jika belum punya `.env`, jalankan tanpa `--env-file .env`:

```bash
docker run --rm -p 8080:8080 llmlingua-token-saver-gateway
```

Jika menjalankan tanpa Makefile tapi tetap ingin cache model persisten, tetap mount volume:

```bash
docker run --rm -p 8080:8080 -v llmlingua-hf-cache:/cache/huggingface llmlingua-token-saver-gateway
```

## Konfigurasi

Konfigurasi dapat diubah lewat environment variable dengan prefix `LLMLINGUA_`:

```text
LLMLINGUA_MODEL_NAME=microsoft/llmlingua-2-xlm-roberta-large-meetingbank
LLMLINGUA_USE_LLMLINGUA2=true
LLMLINGUA_DEVICE_MAP=cpu
LLMLINGUA_HOST=0.0.0.0
LLMLINGUA_PORT=8080
LLMLINGUA_UPSTREAM_BASE_URL=http://host.docker.internal:20128/v1
LLMLINGUA_UPSTREAM_API_KEY=sk-...
LLMLINGUA_DEFAULT_MODEL=9router/cx/gpt-5.5
LLMLINGUA_COMPRESSION_RATE=0.5
LLMLINGUA_MAX_COMPRESS_CHARS=12000
LLMLINGUA_REQUEST_TIMEOUT=300
```

Untuk Docker Desktop, gunakan `host.docker.internal` jika upstream 9router berjalan di host Windows. Untuk mode lokal tanpa Docker, gunakan `http://127.0.0.1:20128/v1`.

Jika server memiliki GPU, gunakan:

```text
LLMLINGUA_DEVICE_MAP=cuda
```

## Endpoint

### Health Check

```http
GET /health
```

Response:

```json
{
  "status": "ok"
}
```

### Compress Prompt

```http
POST /v1/compress
```

Request body:

```json
{
  "prompt": "Tulis ulang instruksi panjang ini menjadi lebih ringkas tanpa menghilangkan konteks penting.",
  "target_rate": 0.5
}
```

Response body:

```json
{
  "original_token_count": 20,
  "compressed_token_count": 10,
  "tokens_saved": 10,
  "saving_percentage": "50.0%",
  "compressed_prompt": "instruksi ringkas tanpa hilang konteks penting"
}
```

Contoh `curl`:

```bash
curl -X POST http://localhost:8080/v1/compress \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Tulis ulang instruksi panjang ini menjadi lebih ringkas tanpa menghilangkan konteks penting.","target_rate":0.5}'
```

### Chat Completions Gateway

Endpoint ini kompatibel dengan format OpenAI chat completions. Gateway akan mengompresi teks pada `messages`, lalu meneruskan request ke upstream 9router. Jika request memakai `"stream": true`, gateway akan meneruskan response SSE streaming dari upstream secara langsung agar kompatibel dengan opencode/AI SDK.

```http
POST /v1/chat/completions
```

Contoh:

```bash
curl -X POST http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"9router/cx/gpt-5.5","stream":true,"messages":[{"role":"user","content":"Tulis ulang instruksi panjang ini menjadi lebih ringkas tanpa menghilangkan konteks penting."}]}'
```

Jika model dikirim dengan prefix provider seperti `9router/cx/gpt-5.5`, gateway akan meneruskannya ke upstream sebagai `cx/gpt-5.5`.

## Validasi

Cek sintaks Python:

```bash
make check
```

Cek lint:

```bash
make lint
```

## Catatan

Model LLMLingua dimuat saat aplikasi import `app.services.compressor`. Startup pertama bisa lebih lama karena model perlu diunduh dan dimuat ke memory.
