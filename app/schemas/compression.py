from pydantic import BaseModel, Field


class CompressionRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    target_rate: float = Field(
        default=0.5,
        gt=0,
        le=1,
        description="Target remaining token ratio. 0.5 means keep about 50% of tokens.",
    )


class CompressionResponse(BaseModel):
    original_token_count: int
    compressed_token_count: int
    tokens_saved: int
    saving_percentage: str
    compressed_prompt: str
