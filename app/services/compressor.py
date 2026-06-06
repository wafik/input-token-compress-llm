from typing import Any

from app.config import settings
from app.schemas.compression import CompressionResponse


class CompressorService:
    def __init__(self) -> None:
        self._compressor: Any | None = None

    @property
    def compressor(self) -> Any:
        if self._compressor is None:
            self._patch_cuda_seed_for_cpu()

            from llmlingua import PromptCompressor

            print("Loading LLMLingua model...")
            self._compressor = PromptCompressor(
                model_name=settings.model_name,
                use_llmlingua2=settings.use_llmlingua2,
                device_map=settings.device_map,
            )
            print("Model loaded successfully!")
        return self._compressor

    def compress(self, prompt: str, target_rate: float) -> CompressionResponse:
        clean_prompt = prompt.strip()
        if not clean_prompt:
            raise ValueError("Prompt tidak boleh kosong")

        if settings.use_llmlingua2:
            results = self.compressor.compress_prompt_llmlingua2(
                clean_prompt,
                rate=target_rate,
                force_tokens=["\n", ".", "!", "?", ","],
                chunk_end_tokens=[".", "\n"],
                drop_consecutive=True,
            )
        else:
            results = self.compressor.compress_prompt(
                clean_prompt,
                rate=target_rate,
                drop_consecutive=True,
            )

        compressed_prompt = results["compressed_prompt"]
        original_token_count = self._token_count(results.get("origin_tokens"), clean_prompt)
        compressed_token_count = self._token_count(results.get("compressed_tokens"), compressed_prompt)
        ratio = compressed_token_count / original_token_count if original_token_count else 0

        return CompressionResponse(
            original_token_count=original_token_count,
            compressed_token_count=compressed_token_count,
            tokens_saved=original_token_count - compressed_token_count,
            saving_percentage=f"{(1 - ratio) * 100:.1f}%",
            compressed_prompt=compressed_prompt,
        )

    def _token_count(self, value: Any, text: str) -> int:
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return int(value)
        if isinstance(value, str) and value.isdigit():
            return int(value)

        tokenizer = getattr(self.compressor, "tokenizer", None)
        if tokenizer is not None:
            return len(tokenizer.encode(text))

        return len(text.split())

    def _patch_cuda_seed_for_cpu(self) -> None:
        if settings.device_map != "cpu":
            return

        import torch

        if torch.cuda.is_available():
            return

        torch.cuda.manual_seed = lambda *_args, **_kwargs: None
        torch.cuda.manual_seed_all = lambda *_args, **_kwargs: None


compressor_service = CompressorService()
