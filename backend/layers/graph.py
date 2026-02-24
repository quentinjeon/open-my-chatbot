"""LangGraph 그래프 조립

9개 레이어 노드를 StateGraph로 연결한다.
전체 흐름: docs/layer-spec.md 흐름도 참조
"""

from __future__ import annotations

import uuid

from models.state import ChatbotState, ChatResponse, ResponsePayload, ResponseMetadata
from layers.l1_receive import l1_receive
from layers.l2_classify import l2_classify
from layers.l3_extract import l3_extract, route_after_extraction
from layers.l4_fetch import l4_fetch
from layers.l5_context import l5_context
from layers.l6_policy import l6_policy
from layers.l7_escalation import l7_escalation
from layers.l8_compose import l8_compose
from layers.l8_5_validate import l8_5_validate
from layers.l9_closing import l9_closing


async def run_pipeline(
    message: str,
    user_key: str,
    channel: str = "web",
    conversation_id: str | None = None,
) -> ChatResponse:
    """9개 레이어 파이프라인 실행.

    MVP: LangGraph 없이 순차 실행. Phase 2에서 StateGraph로 교체.
    교체 시 이 함수 내부만 변경하면 되며, 각 레이어 함수는 그대로 유지.
    """
    if not conversation_id:
        conversation_id = f"conv_{uuid.uuid4().hex[:8]}"

    # 초기 State
    state: ChatbotState = {
        "raw_text": message,
        "user_key": user_key,
        "channel": channel,
        "messages": [],
        "audit_trail": [],
    }

    # L1 ~ L3: 질문 수신 → 의도분류 → 엔티티 추출
    state = _merge(state, l1_receive(state))
    state = _merge(state, l2_classify(state))
    state = _merge(state, l3_extract(state))

    # L3 분기: 엔티티 부족하면 입력폼 요청
    route = route_after_extraction(state)
    if route == "ask_missing_info":
        state = _merge(state, _ask_missing_info(state))
        state = _merge(state, l9_closing(state))
        return _build_response(state, conversation_id)

    # L4 ~ L9: 데이터검색 → 문맥결합 → 정책판단 → 이관판단 → 응답구성 → 응답검증 → 클로징
    state = _merge(state, l4_fetch(state))
    state = _merge(state, l5_context(state))
    state = _merge(state, l6_policy(state))
    state = _merge(state, l7_escalation(state))
    state = _merge(state, l8_compose(state))
    state = _merge(state, l8_5_validate(state))
    state = _merge(state, l9_closing(state))

    return _build_response(state, conversation_id)


def _merge(base: ChatbotState, update: dict) -> ChatbotState:
    """State 병합. LangGraph 교체 시 자동 처리됨."""
    merged = dict(base)
    merged.update(update)
    return merged  # type: ignore[return-value]


def _ask_missing_info(state: ChatbotState) -> dict:
    """엔티티 부족 시 입력폼 요청 응답 생성."""
    intent = state.get("intent", "other")

    prompt_map = {
        "shipping": "주문번호를 알려주시면 배송 상태를 바로 확인해 드릴게요.",
        "return": "교환/반품을 원하시는 주문번호를 알려주세요.",
    }

    return {
        "bubble_text": prompt_map.get(intent, "주문번호를 알려주세요."),
        "buttons": [
            {"label": "최근 주문 조회", "action": "recent_orders"},
            {"label": "상담원 연결", "action": "handoff"},
        ],
        "form_schema": {
            "fields": [{
                "name": "order_number",
                "label": "주문번호",
                "type": "text",
                "placeholder": "주문번호를 입력해 주세요",
            }],
        },
        "tone_type": "polite",
        "handoff_decision": False,
        "template_id": None,
    }


def _build_response(state: ChatbotState, conversation_id: str) -> ChatResponse:
    """최종 State에서 API 응답 객체 생성."""
    buttons_raw = state.get("buttons", [])
    from models.state import ButtonSchema
    buttons = [
        ButtonSchema(
            label=b.get("label", ""),
            action=b.get("action", ""),
            data=b.get("data"),
        )
        for b in buttons_raw
    ]

    return ChatResponse(
        conversation_id=conversation_id,
        response=ResponsePayload(
            bubble_text=state.get("bubble_text"),
            buttons=buttons,
            form_schema=state.get("form_schema"),
        ),
        metadata=ResponseMetadata(
            intent=state.get("intent"),
            intent_confidence=state.get("intent_confidence", 0.0),
            handoff=state.get("handoff_decision", False),
            sources_used=[s.get("name", "") for s in state.get("source_trace", [])],
        ),
    )
