"""L9. 클로징 UI 레이어

채널(web / naver_talktalk)에 맞는 최종 렌더링 페이로드를 생성한다.
명세: docs/layer-spec.md - L9 섹션 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState


def l9_closing(state: ChatbotState) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    channel = state.get("channel", "web")

    bubble_text = state.get("bubble_text", "")
    buttons = state.get("buttons", [])
    form_schema = state.get("form_schema")

    if channel == "naver_talktalk":
        payload = _render_naver_talktalk(bubble_text, buttons, form_schema)
    else:
        payload = _render_web(bubble_text, buttons, form_schema)

    return {
        "final_response": payload,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L9_closing",
            "at": now,
            "channel": channel,
            "has_buttons": len(buttons) > 0,
            "has_form": form_schema is not None,
        }],
    }


def _render_web(text: str, buttons: list[dict], form: dict | None) -> dict:
    """자체 웹 채팅 위젯 포맷."""
    return {
        "type": "web",
        "bubble": {"text": text},
        "buttons": buttons,
        "form": form,
    }


def _render_naver_talktalk(text: str, buttons: list[dict], form: dict | None) -> dict:
    """네이버톡톡 메시지 API 포맷. Phase 2에서 실제 API 스펙에 맞게 수정."""
    composites = []

    # 텍스트 말풍선
    composites.append({
        "type": "text",
        "data": {"text": text},
    })

    # 빠른선택 버튼
    if buttons:
        quick_buttons = [
            {"type": "text", "label": b["label"], "value": b["action"]}
            for b in buttons
        ]
        composites.append({
            "type": "quickReply",
            "data": {"buttons": quick_buttons},
        })

    return {
        "type": "naver_talktalk",
        "composites": composites,
        "form": form,
    }
