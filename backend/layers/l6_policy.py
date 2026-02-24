"""L6. 정책 / 권한 판단 레이어

봇이 응답해도 되는지 최종 판단한다.
명세: docs/layer-spec.md - L6 섹션 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState


def l6_policy(state: ChatbotState) -> dict:
    now = datetime.now(timezone.utc).isoformat()

    requires_auth = (
        state.get("needs_identity_verification", False)
        # Phase 2: 실제 인증 상태 확인
    )

    # 장애 중 확답 금지
    restricted = False
    policy_note = None
    incident = state.get("active_incident")
    if incident:
        restricted = True
        policy_note = f"현재 {incident.get('incident_type', '시스템')} 관련 장애 진행 중. 확정 답변 불가."

    # 봇 응답 가능 여부
    missing = state.get("missing_fields", [])
    confidence = state.get("intent_confidence", 0.0)

    can_answer = (
        not requires_auth
        and not restricted
        and len(missing) == 0
        and confidence >= 0.7
    )

    return {
        "bot_can_answer": can_answer,
        "requires_verification": requires_auth,
        "restricted_response": restricted,
        "policy_note": policy_note,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L6_policy",
            "at": now,
            "can_answer": can_answer,
            "requires_auth": requires_auth,
            "restricted": restricted,
        }],
    }


def route_after_policy(state: ChatbotState) -> str:
    """L6 이후 분기: 본인확인 필요 여부."""
    if state.get("requires_verification"):
        return "verify_identity"
    return "escalation_check"
