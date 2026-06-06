from copy import deepcopy
from collections.abc import AsyncIterator
from typing import Any

import httpx
from fastapi import HTTPException
from fastapi.responses import Response, StreamingResponse

from app.config import settings
from app.services.compressor import compressor_service


class ChatGatewayService:
    async def create_chat_completion(self, payload: dict[str, Any]) -> Any:
        upstream_payload = deepcopy(payload)
        upstream_payload["model"] = self._normalize_model(upstream_payload.get("model"))
        upstream_payload["messages"] = self._compress_messages(upstream_payload.get("messages", []))

        url = f"{settings.upstream_base_url.rstrip('/')}/chat/completions"
        headers = self._upstream_headers()

        if upstream_payload.get("stream") is True:
            return await self._stream_chat_completion(url, upstream_payload, headers)

        async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
            try:
                response = await client.post(url, json=upstream_payload, headers=headers)
            except httpx.RequestError as exc:
                raise HTTPException(status_code=502, detail=f"Upstream request failed: {exc}") from exc

        if response.status_code >= 400:
            raise HTTPException(status_code=response.status_code, detail=response.text)

        try:
            return response.json()
        except ValueError:
            return Response(
                content=response.content,
                media_type=response.headers.get("content-type", "text/plain"),
                status_code=response.status_code,
            )

    async def _stream_chat_completion(
        self,
        url: str,
        payload: dict[str, Any],
        headers: dict[str, str],
    ) -> StreamingResponse:
        client = httpx.AsyncClient(timeout=None)
        request = client.build_request("POST", url, json=payload, headers=headers)

        try:
            response = await client.send(request, stream=True)
        except httpx.RequestError as exc:
            await client.aclose()
            raise HTTPException(status_code=502, detail=f"Upstream request failed: {exc}") from exc

        if response.status_code >= 400:
            body = await response.aread()
            await response.aclose()
            await client.aclose()
            raise HTTPException(status_code=response.status_code, detail=body.decode(errors="replace"))

        async def event_stream() -> AsyncIterator[bytes]:
            try:
                async for chunk in response.aiter_bytes():
                    yield chunk
            finally:
                await response.aclose()
                await client.aclose()

        return StreamingResponse(
            event_stream(),
            media_type=response.headers.get("content-type", "text/event-stream"),
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    def _upstream_headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if settings.upstream_api_key:
            headers["Authorization"] = f"Bearer {settings.upstream_api_key}"
        return headers

    def _normalize_model(self, model: Any) -> str:
        if not model:
            return settings.default_model
        model_name = str(model)
        if model_name.startswith("9router/"):
            return model_name.removeprefix("9router/")
        return model_name

    def _compress_messages(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
        compressed_messages = []
        for message in messages:
            compressed_message = deepcopy(message)
            compressed_message["content"] = self._compress_content(message.get("content"))
            compressed_messages.append(compressed_message)
        return compressed_messages

    def _compress_content(self, content: Any) -> Any:
        if isinstance(content, str):
            return self._compress_text(content)

        if isinstance(content, list):
            return [self._compress_content_part(part) for part in content]

        return content

    def _compress_content_part(self, part: Any) -> Any:
        if not isinstance(part, dict):
            return part

        compressed_part = deepcopy(part)
        if compressed_part.get("type") == "text" and isinstance(compressed_part.get("text"), str):
            compressed_part["text"] = self._compress_text(compressed_part["text"])
        return compressed_part

    def _compress_text(self, text: str) -> str:
        clean_text = text.strip()
        if not clean_text:
            return text
        if settings.max_compress_chars and len(clean_text) > settings.max_compress_chars:
            return text
        return compressor_service.compress(clean_text, settings.compression_rate).compressed_prompt


chat_gateway_service = ChatGatewayService()
