from fastapi import APIRouter, HTTPException

from app.schemas.compression import CompressionRequest, CompressionResponse
from app.services.compressor import compressor_service


router = APIRouter(prefix="/v1", tags=["compression"])


@router.post("/compress", response_model=CompressionResponse)
async def compress_prompt(payload: CompressionRequest):
    try:
        return compressor_service.compress(
            prompt=payload.prompt,
            target_rate=payload.target_rate,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
