"""L8. 응답 구성 레이어

조회된 데이터와 정책 판단 결과를 바탕으로 실제 응답 내용을 조립한다.
명세: docs/layer-spec.md - L8 섹션 참조
응답 분기: docs/query-mapping.md 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState
from tools.sheet_service import get_template


def l8_compose(state: ChatbotState) -> dict:
    now = datetime.now(timezone.utc).isoformat()

    # 상담원 이관인 경우
    if state.get("handoff_decision"):
        return _compose_handoff_response(state, now)

    # 봇 응답
    intent = state.get("intent", "other")
    facts = state.get("facts", {})
    sentiment = state.get("customer_sentiment", "neutral")

    tone = _decide_tone(sentiment)
    bubble, template_id = _compose_by_intent(intent, facts, tone)

    # 장애 공지 있으면 앞에 추가
    incident = state.get("active_incident")
    if incident:
        incident_msg = incident.get("customer_message", "")
        bubble = f"[안내] {incident_msg}\n\n{bubble}"

    buttons = _generate_buttons(intent, facts, state.get("handoff_decision", False))
    form = _generate_form(state.get("missing_fields", []))

    return {
        "bubble_text": bubble,
        "buttons": buttons,
        "form_schema": form,
        "tone_type": tone,
        "template_id": template_id,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L8_compose",
            "at": now,
            "tone": tone,
            "template_id": template_id,
            "has_incident": incident is not None,
        }],
    }


def _compose_handoff_response(state: ChatbotState, now: str) -> dict:
    return {
        "bubble_text": "더 정확한 안내를 위해 상담원을 연결해 드리겠습니다. 잠시만 기다려 주세요.",
        "buttons": [
            {"label": "상담원 연결 대기", "action": "wait_agent"},
        ],
        "form_schema": None,
        "tone_type": "apologetic",
        "template_id": "TMPL_HANDOFF",
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L8_compose",
            "at": now,
            "tone": "apologetic",
            "template_id": "TMPL_HANDOFF",
            "handoff": True,
        }],
    }


def _decide_tone(sentiment: str) -> str:
    if sentiment in ("negative", "escalated"):
        return "apologetic"
    return "polite"


def _compose_by_intent(intent: str, facts: dict, tone: str) -> tuple[str, str]:
    """Intent별 응답 문구 생성. docs/query-mapping.md 응답 분기 기준."""
    if intent == "shipping":
        return _compose_shipping(facts)
    elif intent == "coupon":
        return _compose_coupon(facts)
    elif intent == "return":
        return _compose_return(facts)
    else:
        return "무엇을 도와드릴까요?", "TMPL_GENERAL"


def _compose_shipping(facts: dict) -> tuple[str, str]:
    shipment = facts.get("shipment", {})
    order = facts.get("order", {})

    status = shipment.get("shipment_status", order.get("order_status", ""))

    if status in ("배송중", "배달중", "in_transit"):
        carrier = shipment.get("carrier_name", "택배사")
        tracking = shipment.get("tracking_number", "")
        eta = shipment.get("estimated_delivery_date", "확인 중")
        text = f"주문하신 상품은 {carrier}로 발송되었으며, {eta} 도착 예정입니다.\n송장번호: {tracking}"
        return text, "TMPL_SHIP_TRANSIT"

    if status in ("배송완료", "delivered"):
        text = "주문하신 상품이 배송 완료되었습니다. 상품은 잘 받으셨나요?"
        return text, "TMPL_SHIP_DELIVERED"

    if shipment.get("delay_flag"):
        reason = shipment.get("delay_reason", "물량 증가")
        text = f"배송이 지연되고 있어 죄송합니다. 사유: {reason}\n빠른 시일 내 도착할 수 있도록 확인하겠습니다."
        return text, "TMPL_SHIP_DELAYED"

    # 배송 전
    text = "주문이 확인되었으며, 상품 준비 중입니다. 발송 시 알림을 보내드리겠습니다."
    return text, "TMPL_SHIP_PREPARING"


def _compose_coupon(facts: dict) -> tuple[str, str]:
    events = facts.get("event_rules", [])
    coupons = facts.get("user_coupons", [])

    if events:
        event_names = [e.get("event_name", "") for e in events[:3]]
        text = f"현재 진행 중인 이벤트: {', '.join(event_names)}\n자세한 조건은 이벤트 페이지에서 확인해 주세요."
        return text, "TMPL_COUPON_EVENTS"

    if coupons:
        available = [c for c in coupons if c.get("user_coupon_status") == "다운로드"]
        text = f"고객님이 보유하신 사용 가능 쿠폰은 {len(available)}장입니다."
        return text, "TMPL_COUPON_LIST"

    text = "현재 진행 중인 이벤트를 확인해 보시겠어요?"
    return text, "TMPL_COUPON_GENERAL"


def _compose_return(facts: dict) -> tuple[str, str]:
    policy = facts.get("return_policy", {})

    if isinstance(policy, list) and policy:
        policy = policy[0]

    if policy:
        msg = policy.get("template_message", "")
        if msg:
            return msg, "TMPL_RETURN_POLICY"

    text = "교환/반품을 원하시면 주문번호와 사유를 알려주세요. 정책에 따라 안내해 드리겠습니다."
    return text, "TMPL_RETURN_GENERAL"


def _generate_buttons(intent: str, facts: dict, handoff: bool) -> list[dict]:
    """후속 버튼 생성. docs/query-mapping.md 후속 버튼 섹션 기준."""
    buttons = []

    if intent == "shipping":
        shipment = facts.get("shipment", {})
        if shipment.get("shipment_status") in ("배송중", "in_transit"):
            buttons.append({"label": "배송 실시간 추적", "action": "track"})
        elif shipment.get("shipment_status") in ("배송완료", "delivered"):
            buttons.append({"label": "교환/반품 신청", "action": "return_request"})
    elif intent == "coupon":
        buttons.append({"label": "내 쿠폰 목록", "action": "my_coupons"})
        buttons.append({"label": "진행중 이벤트", "action": "events"})
    elif intent == "return":
        buttons.append({"label": "반품 신청하기", "action": "return_request"})

    buttons.append({"label": "다른 문의", "action": "reset"})
    buttons.append({"label": "상담원 연결", "action": "handoff"})

    return buttons


def _generate_form(missing_fields: list[str]) -> dict | None:
    """부족한 정보 입력폼 생성."""
    if not missing_fields:
        return None

    fields = []
    for field in missing_fields:
        if field == "order_number":
            fields.append({
                "name": "order_number",
                "label": "주문번호",
                "type": "text",
                "placeholder": "주문번호를 입력해 주세요",
            })

    return {"fields": fields} if fields else None
