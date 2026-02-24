from fastapi import APIRouter
from pydantic import BaseModel

from layers.graph import run_pipeline
from models.state import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/query", response_model=ChatResponse)
async def chat_query(request: ChatRequest):
    """고객 질문을 받아 9개 레이어 파이프라인을 실행하고 응답을 반환한다."""
    result = await run_pipeline(
        message=request.message,
        user_key=request.user_key,
        channel=request.channel,
        conversation_id=request.conversation_id,
    )
    return result
