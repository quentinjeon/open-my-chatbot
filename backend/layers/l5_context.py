"""L5. 대화 문맥 결합 레이어

기존 대화 이력을 결합하고 감정 상태를 종합한다.
명세: docs/layer-spec.md - L5 섹션 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState


def l5_context(state: ChatbotState) -> dict:
    now = datetime.now(timezone.utc).isoformat()

    messages = state.get("messages", [])
    emotion = state.get("emotion_signal", "neutral")

    # MVP: 간단한 문맥 분석
    repeat_flag = _detect_repeat(messages, state.get("intent"))
    sentiment = _aggregate_sentiment(emotion, messages)
    promised = False  # Phase 2에서 구현
    summary = _build_summary(state)

    return {
        "context_summary": summary,
        "customer_sentiment": sentiment,
        "repeat_issue_flag": repeat_flag,
        "promised_action_flag": promised,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L5_context",
            "at": now,
            "sentiment": sentiment,
            "repeat": repeat_flag,
        }],
    }


def _detect_repeat(messages: list, current_intent: str | None) -> bool:
    """이전 대화에서 같은 intent가 반복되는지 확인."""
    if not messages or not current_intent:
        return False
    # MVP: 메시지 내용에서 동일 의도 반복 감지 (간이)
    return len(messages) >= 4


def _aggregate_sentiment(current_emotion: str | None, messages: list) -> str:
    """감정 상태 종합."""
    if current_emotion == "angry":
        return "escalated"
    if current_emotion == "frustrated":
        return "negative"
    return "neutral"


def _build_summary(state: ChatbotState) -> str:
    """현재 상태 기반 요약 생성."""
    intent = state.get("intent", "unknown")
    entities = state.get("entities", {})

    parts = [f"고객 문의 유형: {intent}"]
    if entities:
        parts.append(f"확인된 정보: {entities}")

    return " | ".join(parts)
