# Plan Uji Coba Compress Input Token dengan LLM Linuga Microsoft

## 1. Tujuan

Menguji efektivitas teknik kompresi input token untuk penggunaan LLM Linuga Microsoft, dengan fokus pada pengurangan jumlah token input tanpa menurunkan kualitas jawaban secara signifikan.

## 2. Latar Belakang

Input prompt yang panjang dapat meningkatkan biaya, latensi, dan risiko konteks tidak efisien. Eksperimen ini bertujuan menemukan strategi kompresi prompt yang tetap menjaga akurasi, kelengkapan, dan relevansi output LLM.

## 3. Ruang Lingkup

Eksperimen mencakup:

- Kompresi instruksi sistem atau developer prompt.
- Kompresi user prompt panjang.
- Kompresi konteks dokumen atau knowledge base.
- Perbandingan output sebelum dan sesudah kompresi.
- Evaluasi token usage, latensi, dan kualitas respons.

Eksperimen tidak mencakup:

- Fine-tuning model.
- Perubahan arsitektur model.
- Evaluasi keamanan secara penuh di luar prompt compression.

## 4. Hipotesis

Dengan teknik kompresi prompt yang terstruktur, jumlah input token dapat dikurangi minimal 30% tanpa penurunan kualitas output lebih dari 10% berdasarkan rubrik evaluasi manual.

## 5. Metrik Keberhasilan

| Metrik | Target |
| --- | --- |
| Pengurangan input token | >= 30% |
| Penurunan kualitas jawaban | <= 10% |
| Perubahan latensi | Turun atau tetap stabil |
| Kepatuhan terhadap instruksi | Tidak menurun signifikan |
| Konsistensi format output | Tetap sesuai instruksi |

## 6. Dataset Uji

Siapkan 20-50 contoh prompt dari skenario nyata Linuga Microsoft.

Kategori prompt:

- Tanya jawab berbasis dokumen.
- Ringkasan dokumen panjang.
- Instruksi multi-step.
- Prompt dengan aturan format ketat.
- Prompt percakapan customer support.
- Prompt teknis atau coding.

Setiap item dataset berisi:

- ID kasus uji.
- Prompt asli.
- Konteks tambahan jika ada.
- Expected behavior.
- Kriteria penilaian kualitas.

## 7. Strategi Kompresi yang Diuji

### 7.1 Baseline Tanpa Kompresi

Prompt dikirim apa adanya sebagai pembanding utama.

### 7.2 Kompresi Manual Ringkas

Menghapus pengulangan, filler words, contoh yang tidak wajib, dan instruksi yang redundan.

### 7.3 Kompresi Struktur Bullet

Mengubah paragraf panjang menjadi bullet pendek dengan label eksplisit seperti `Goal`, `Rules`, `Context`, dan `Output`.

### 7.4 Kompresi Simbolik atau Abbreviation

Menggunakan singkatan konsisten untuk aturan yang sering muncul.

Contoh:

```text
FMT=Markdown, LANG=id, TONE=concise, NO_HALLUCINATION=true
```

### 7.5 Kompresi Konteks Berbasis Ringkasan

Dokumen panjang diringkas terlebih dahulu menjadi konteks padat sebelum digunakan dalam prompt utama.

### 7.6 Kompresi Selektif Berbasis Relevansi

Hanya bagian konteks yang relevan dengan pertanyaan yang dimasukkan ke prompt.

## 8. Desain Eksperimen

Untuk setiap prompt uji, jalankan variasi berikut:

| Varian | Deskripsi |
| --- | --- |
| A | Prompt asli tanpa kompresi |
| B | Prompt manual ringkas |
| C | Prompt bullet terstruktur |
| D | Prompt simbolik |
| E | Prompt dengan konteks ringkasan |
| F | Prompt dengan konteks selektif |

Setiap varian dicatat:

- Input token.
- Output token.
- Total token.
- Latensi.
- Respons model.
- Skor kualitas.
- Catatan error atau deviasi.

## 9. Rubrik Evaluasi Kualitas

Gunakan skor 1-5 untuk setiap aspek.

| Aspek | Definisi |
| --- | --- |
| Akurasi | Jawaban benar sesuai konteks |
| Kelengkapan | Semua poin penting terjawab |
| Relevansi | Tidak melebar dari pertanyaan |
| Kepatuhan format | Sesuai format yang diminta |
| Kejelasan | Mudah dipahami dan tidak ambigu |
| Konsistensi bahasa | Mengikuti bahasa yang diminta |

Skor kualitas total:

```text
quality_score = rata-rata semua aspek
quality_drop = ((baseline_score - compressed_score) / baseline_score) * 100
```

## 10. Template Pencatatan Hasil

| Test ID | Varian | Input Token | Output Token | Total Token | Latensi | Quality Score | Quality Drop | Catatan |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| T001 | A | | | | | | | |
| T001 | B | | | | | | | |
| T001 | C | | | | | | | |

## 11. Langkah Pelaksanaan

1. Kumpulkan 20-50 prompt nyata atau representatif.
2. Buat baseline run menggunakan prompt asli.
3. Buat versi kompresi untuk setiap strategi.
4. Jalankan semua varian pada LLM Linuga Microsoft dengan konfigurasi model yang sama.
5. Catat token usage, latensi, dan output.
6. Nilai kualitas output menggunakan rubrik yang sama.
7. Bandingkan penghematan token terhadap penurunan kualitas.
8. Identifikasi strategi terbaik per kategori prompt.
9. Susun rekomendasi format prompt terkompresi.
10. Buat keputusan apakah strategi layak dipakai di production atau perlu iterasi.

## 12. Kontrol Eksperimen

Pastikan faktor berikut tetap konsisten:

- Model dan versi model.
- Temperature.
- Top-p atau parameter sampling lain.
- Max output token.
- System prompt dasar.
- Urutan pesan jika menggunakan chat format.
- Dataset uji.

## 13. Risiko dan Mitigasi

| Risiko | Dampak | Mitigasi |
| --- | --- | --- |
| Kompresi menghapus konteks penting | Jawaban salah | Review manual dan gunakan konteks selektif berbasis relevansi |
| Singkatan membuat instruksi ambigu | Format tidak konsisten | Buat kamus singkatan tetap |
| Ringkasan awal mengandung bias | Output ikut bias | Bandingkan dengan prompt asli dan audit sampel |
| Evaluasi manual subjektif | Skor tidak stabil | Gunakan minimal 2 evaluator atau rubrik detail |
| Token turun tetapi output memburuk | Tidak layak production | Tetapkan batas maksimal quality drop |

## 14. Kriteria Keputusan

Strategi dianggap layak jika memenuhi semua kondisi berikut:

- Input token berkurang minimal 30%.
- Quality drop maksimal 10%.
- Tidak ada pelanggaran format penting.
- Tidak meningkatkan hallucination pada kasus berbasis dokumen.
- Latensi turun atau tidak naik signifikan.

Jika beberapa strategi lolos, pilih strategi dengan quality score tertinggi, bukan hanya token paling rendah.

## 15. Output Akhir Eksperimen

Deliverable yang perlu dibuat:

- Dataset prompt uji.
- File hasil eksperimen dalam CSV atau spreadsheet.
- Ringkasan analisis per strategi.
- Rekomendasi prompt template terkompresi.
- Daftar aturan kompresi yang aman digunakan.
- Daftar kasus yang tidak boleh dikompresi agresif.

## 16. Rekomendasi Awal Template Prompt Terkompresi

Gunakan format berikut sebagai kandidat awal:

```text
TASK: <tujuan utama>
CTX: <konteks relevan saja>
RULES:
- <aturan wajib 1>
- <aturan wajib 2>
OUT: <format output>
LANG: id
```

Contoh:

```text
TASK: Ringkas dokumen untuk eksekutif.
CTX: <isi dokumen relevan>
RULES:
- Jangan tambah fakta di luar CTX.
- Sorot risiko dan keputusan penting.
OUT: 5 bullet + 3 rekomendasi.
LANG: id
```

## 17. Timeline

| Hari | Aktivitas |
| --- | --- |
| 1 | Siapkan dataset dan rubrik |
| 2 | Buat varian prompt terkompresi |
| 3 | Jalankan baseline dan semua varian |
| 4 | Evaluasi kualitas dan analisis token |
| 5 | Susun rekomendasi dan template final |

## 18. Catatan Implementasi

Jika tersedia API token usage dari LLM Linuga Microsoft, gunakan nilai resmi dari response API. Jika tidak tersedia, gunakan tokenizer yang paling mendekati model tersebut dan beri catatan bahwa angka token bersifat estimasi.

### 18.1 Instalasi Dependency Gateway

Untuk uji coba runtime compression berbasis LLMLingua, siapkan environment Python lalu install dependency berikut:

Jika menggunakan `uv`, jalankan:

```bash
uv sync
```

Disarankan menggunakan Python `3.12` karena dependency ML seperti `torch` dan `transformers` lebih stabil tersedia dibanding Python terbaru. Jika download dari PyPI lambat, gunakan Makefile target berikut:

```bash
make install-mirror
```

Mirror default dapat diganti lewat variable `PYPI_MIRROR`:

```bash
make install-mirror PYPI_MIRROR=https://pypi.org/simple
```

Jika menggunakan `pip`, jalankan:

```bash
pip install fastapi uvicorn llmlingua torch pydantic-settings
```

### 18.2 Struktur Gateway Modular

Gateway ini menggunakan model LLMLingua-2 karena ukurannya relatif kecil, berjalan cepat bahkan di CPU server, dan efisien untuk membuang token yang kurang penting seperti filler words tanpa menghilangkan entitas penting.

Struktur implementasi:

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
requirements.txt            # Dependency Python
Makefile                    # Shortcut command install, run, dev, check, lint
```

Konfigurasi dapat diubah lewat environment variable dengan prefix `LLMLINGUA_`:

```text
LLMLINGUA_MODEL_NAME=microsoft/llmlingua-2-xlm-roberta-large-meeting-bank
LLMLINGUA_DEVICE_MAP=cpu
LLMLINGUA_HOST=0.0.0.0
LLMLINGUA_PORT=8080
```

Contoh service utama di `app/services/compressor.py`:

```python
from llmlingua import PromptCompressor

from app.config import settings
from app.schemas.compression import CompressionResponse


class CompressorService:
    def __init__(self) -> None:
        print("Loading LLMLingua model...")
        self._compressor = PromptCompressor(
            model_name=settings.model_name,
            device_map=settings.device_map,
        )
        print("Model loaded successfully!")

    def compress(self, prompt: str, target_rate: float) -> CompressionResponse:
        clean_prompt = prompt.strip()
        if not clean_prompt:
            raise ValueError("Prompt tidak boleh kosong")

        results = self._compressor.compress_prompt(
            clean_prompt,
            rate=target_rate,
            drop_consecutive=True,
        )

        return CompressionResponse(
            original_token_count=results["origin_tokens"],
            compressed_token_count=results["compressed_tokens"],
            tokens_saved=results["origin_tokens"] - results["compressed_tokens"],
            saving_percentage=f"{(1 - results['ratio']) * 100:.1f}%",
            compressed_prompt=results["compressed_prompt"],
        )
```

Jalankan gateway dengan salah satu perintah berikut:

```bash
python run.py
```

atau:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Contoh request uji:

```bash
curl -X POST http://localhost:8080/v1/compress \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Tulis ulang instruksi panjang ini menjadi lebih ringkas tanpa menghilangkan konteks penting.","target_rate":0.5}'
```

## 19. Pertanyaan Terbuka

- Apakah LLM Linuga Microsoft menyediakan token usage per request?
- Apakah ada tokenizer resmi untuk model yang digunakan?
- Apakah kompresi akan dilakukan offline sebelum request atau runtime di aplikasi?
- Apakah output perlu dievaluasi oleh manusia, LLM judge, atau kombinasi keduanya?
- Apakah ada batas maksimal latensi tambahan untuk proses kompresi?
