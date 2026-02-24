"""L7. 상담원 이관 판단 레이어 (에스컬레이션 엔진)

점수 기반으로 상담사 이관 여부를 결정한다.
명세: docs/layer-spec.md - L7 섹션 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState

# 이관 판단 점수표 (docs/layer-spec.md 기준)
ESCALATION_THRESHOLD = 50
URGENT_THRESHOLD = 80

HUMAN_REQUEST_KEYWORDS = ["상담원", "상담사", "사람", "담당자", "매니저", "연결해"]


def l7_escalation(state: ChatbotState) -> dict:
    now = datetime.now(timezone.utc).isoformat()

    score = 0
    reasons: list[str] = []

    # 의도 신뢰도 낮음
    if state.get("intent_confidence", 1.0) < 0.5:
        score += 40
        reasons.append("의도 분류 신뢰도 낮음")

    # 데이터 부족
    missing = state.get("missing_fields", [])
    if len(missing) >= 2:
        score += 30
        reasons.append(f"데이터 부족: {missing}")

    # 강한 불만
    if state.get("customer_sentiment") == "escalated":
        score += 50
        reasons.append("고객 강한 불만 감지")

    # 반복 문의
    if state.get("repeat_issue_flag"):
        score += 30
        reasons.append("동일 문의 반복")

    # 이전 약속 미이행
    if state.get("promised_action_flag"):
        score += 20
        reasons.append("이전 상담원 약속 미이행 가능성")

    # 응답 제한 (장애 등)
    if state.get("restricted_response"):
        score += 40
        reasons.append("시스템 장애로 확답 불가")

    # 클레임/보상 Intent
    if state.get("intent") in ("complaint", "legal", "compensation"):
        score += 60
        reasons.append("클레임/보상/법적 이슈")

    # 고객이 직접 상담원 요청
    raw = state.get("raw_text", "")
    if any(kw in raw for kw in HUMAN_REQUEST_KEYWORDS):
        score += 100
        reasons.append("고객 직접 상담원 요청")

    # 판단
    handoff = score >= ESCALATION_THRESHOLD
    if score >= URGENT_THRESHOLD:
        priority = "urgent"
    elif score >= ESCALATION_THRESHOLD:
        priority = "high"
    else:
        priority = "normal"

    # 이관 패키지
    payload = None
    if handoff:
        payload = {
            "customer_question": raw,
            "intent": state.get("intent"),
            "entities": state.get("entities", {}),
            "fetched_data_summary": _summarize_facts(state.get("facts", {})),
            "already_told_customer": state.get("context_summary"),
            "sentiment": state.get("customer_sentiment"),
            "recommended_action": _recommend_action(state),
            "escalation_reasons": reasons,
        }

    return {
        "handoff_decision": handoff,
        "handoff_reason": "; ".join(reasons) if reasons else None,
        "handoff_priority": priority,
        "handoff_payload": payload,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L7_escalation",
            "at": now,
            "score": score,
            "decision": "handoff" if handoff else "bot_respond",
            "reasons": reasons,
        }],
    }


def _summarize_facts(facts: dict) -> str:
    """조회된 데이터 요약."""
    parts = []
    if "order" in facts:
        order = facts["order"]
        parts.append(f"주문상태: {order.get('order_status', '알 수 없음')}")
    if "shipment" in facts:
        ship = facts["shipment"]
        parts.append(f"배송상태: {ship.get('shipment_status', '알 수 없음')}")
    return " | ".join(parts) if parts else "조회된 데이터 없음"


def _recommend_action(state: ChatbotState) -> str:
    """상담사에게 추천할 액션."""
    intent = state.get("intent", "other")
    sentiment = state.get("customer_sentiment", "neutral")

    if sentiment == "escalated":
        return "감정 안정 후 사안 처리. 사과 우선."
    if intent == "return":
        return "반품/교환 절차 안내 및 접수."
    if intent == "shipping":
        return "배송 상태 직접 확인 후 안내."
    return "고객 요청 사항 확인 후 처리."
