"""챗봇 상태 모델 및 API 요청/응답 모델.

State 필드 상세: docs/layer-spec.md 참조
"""

from __future__ import annotations

from typing import TypedDict

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# LangGraph State (9개 레이어가 공유하는 상태)
# ---------------------------------------------------------------------------

class ChatbotState(TypedDict, total=False):
    # L1: 질문 수신
    raw_text: str
    channel: str
    user_key: str
    input_type: str
    timestamp: str

    # L2: 의도분류
    intent: str | None
    intent_confidence: float
    sub_intent: str | None

    # L3: 엔티티 추출
    entities: dict
    needs_identity_verification: bool
    emotion_signal: str | None

    # L4: 데이터 검색
    facts: dict
    missing_fields: list[str]
    data_freshness: dict
    source_trace: list[dict]
    active_incident: dict | None

    # L5: 대화 문맥 결합
    messages: list
    context_summary: str | None
    customer_sentiment: str
    repeat_issue_flag: bool
    promised_action_flag: bool
    personal_context: dict | None
    customer_profile: dict | None

    # L6: 정책/권한 판단
    bot_can_answer: bool
    requires_verification: bool
    restricted_response: bool
    policy_note: str | None

    # L7: 상담원 이관 판단
    handoff_decision: bool
    handoff_reason: str | None
    handoff_priority: str
    handoff_payload: dict | None

    # L8: 응답 구성
    bubble_text: str | None
    buttons: list[dict]
    form_schema: dict | None
    tone_type: str
    template_id: str | None

    # L8.5: 응답 검증
    validation_passed: bool
    validation_issues: list[str]

    # L9: 클로징 UI
    final_response: dict | None

    # 공통: 감사 로그
    audit_trail: list[dict]


# ---------------------------------------------------------------------------
# API 요청/응답 모델
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(..., description="고객 질문 텍스트")
    user_key: str = Field(..., description="채널별 사용자 식별키")
    channel: str = Field(default="web", description="채널 (web / naver_talktalk)")
    conversation_id: str | None = Field(default=None, description="대화 세션 ID")


class ButtonSchema(BaseModel):
    label: str
    action: str
    data: dict | None = None


class ResponsePayload(BaseModel):
    bubble_text: str | None = None
    buttons: list[ButtonSchema] = []
    form_schema: dict | None = None


class ResponseMetadata(BaseModel):
    intent: str | None = None
    intent_confidence: float = 0.0
    handoff: bool = False
    sources_used: list[str] = []


class ChatResponse(BaseModel):
    conversation_id: str
    response: ResponsePayload
    metadata: ResponseMetadata
