"""L3. 엔티티 추출 / 식별 레이어

질문에서 조회에 필요한 키(주문번호, 상품명 등)를 추출한다.
명세: docs/layer-spec.md - L3 섹션 참조
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

from models.state import ChatbotState

# Intent별 필수 엔티티 (docs/query-mapping.md 참조)
REQUIRED_ENTITIES: dict[str, list[str]] = {
    "shipping": ["order_number"],
    "return": ["order_number"],
    "coupon": [],
}

EMOTION_KEYWORDS = {
    "angry": ["화나", "짜증", "최악", "어이없", "미치"],
    "frustrated": ["답답", "왜 이래", "또", "계속", "안 돼"],
}


def l3_extract(state: ChatbotState) -> dict:
    raw_text = state.get("raw_text", "")
    intent = state.get("intent", "other")
    now = datetime.now(timezone.utc).isoformat()

    entities = _extract_entities(raw_text)
    emotion = _detect_emotion(raw_text)
    needs_verification = intent in ("login", "payment", "personal_info")

    return {
        "entities": entities,
        "needs_identity_verification": needs_verification,
        "emotion_signal": emotion,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L3_extract",
            "at": now,
            "entities_found": list(entities.keys()),
            "emotion": emotion,
        }],
    }


def _extract_entities(text: str) -> dict:
    """정규식 기반 엔티티 추출. MVP용 간이 구현."""
    entities: dict = {}

    # 주문번호 패턴: 숫자-숫자 또는 연속 숫자 8자리 이상
    order_patterns = [
        r"\d{8,}-\d{3,}",        # 20250224-00123
        r"[A-Z]?\d{10,}",        # 1234567890123
    ]
    for pattern in order_patterns:
        match = re.search(pattern, text)
        if match:
            entities["order_number"] = match.group()
            break

    return entities


def _detect_emotion(text: str) -> str | None:
    """감정 키워드 기반 탐지."""
    for emotion, keywords in EMOTION_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return emotion
    return "neutral"


def route_after_extraction(state: ChatbotState) -> str:
    """L3 이후 분기: 필수 엔티티가 충분한지 판단."""
    intent = state.get("intent", "other")
    entities = state.get("entities", {})

    required = REQUIRED_ENTITIES.get(intent, [])
    missing = [k for k in required if not entities.get(k)]

    if missing:
        return "ask_missing_info"
    return "fetch_data"
