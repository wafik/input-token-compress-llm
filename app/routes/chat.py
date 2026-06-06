from fastapi import APIRouter

from app.schemas.chat import ChatCompletionRequest
from app.services.chat_gateway import chat_gateway_service


router = APIRouter(prefix="/v1", tags=["chat"])


@router.post("/chat/completions")
async def create_chat_completion(payload: ChatCompletionRequest):
    return await chat_gateway_service.create_chat_completion(payload.model_dump(exclude_none=True))
