"""L2. 의도분류 레이어

고객 질문을 분석하여 intent를 분류한다.
명세: docs/layer-spec.md - L2 섹션 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState


# MVP: 규칙 기반 분류 (Phase 2에서 LLM 분류로 교체)
KEYWORD_INTENT_MAP = {
    "shipping": ["배송", "택배", "송장", "운송장", "언제 와", "도착", "배달"],
    "coupon": ["쿠폰", "할인", "프로모션", "이벤트", "적용", "할인코드"],
    "return": ["교환", "반품", "환불", "취소", "불량", "오배송", "반송"],
    "complaint": ["화나", "짜증", "최악", "신고", "소보원", "사기"],
    "human_request": ["상담원", "상담사", "사람", "담당자", "매니저", "연결"],
}


def l2_classify(state: ChatbotState) -> dict:
    raw_text = state.get("raw_text", "")
    now = datetime.now(timezone.utc).isoformat()

    intent, confidence, sub_intent = _classify_by_keywords(raw_text)

    return {
        "intent": intent,
        "intent_confidence": confidence,
        "sub_intent": sub_intent,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L2_classify",
            "at": now,
            "intent": intent,
            "confidence": confidence,
        }],
    }


def _classify_by_keywords(text: str) -> tuple[str, float, str | None]:
    """키워드 매칭 기반 의도 분류. MVP용 간이 구현."""
    scores: dict[str, int] = {}
    for intent, keywords in KEYWORD_INTENT_MAP.items():
        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            scores[intent] = score

    if not scores:
        return "other", 0.3, None

    best_intent = max(scores, key=scores.get)  # type: ignore[arg-type]
    confidence = min(0.5 + scores[best_intent] * 0.15, 0.95)

    return best_intent, confidence, None
