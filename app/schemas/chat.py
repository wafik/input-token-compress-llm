from typing import Any

from pydantic import BaseModel, Field


class ChatCompletionRequest(BaseModel):
    model: str | None = None
    messages: list[dict[str, Any]] = Field(..., min_length=1)

    model_config = {"extra": "allow"}
