from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.chat import router as chat_router

app = FastAPI(
    title="커머스 상담 챗봇 API",
    version="0.1.0",
    description="데이터 출처 기반 CS 상담 챗봇",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/chat", tags=["chat"])


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "0.1.0"}
