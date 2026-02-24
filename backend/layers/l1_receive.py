"""L1. 질문 수신 레이어

입력 채널에서 들어온 원문을 파싱하고 기본 메타데이터를 기록한다.
명세: docs/layer-spec.md - L1 섹션 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState


def l1_receive(state: ChatbotState) -> dict:
    raw = state.get("raw_text", "")
    input_type = state.get("input_type", "text")

    # 버튼 클릭이나 폼 제출인 경우 input_type이 이미 설정됨
    if not input_type or input_type == "text":
        input_type = "text"

    now = datetime.now(timezone.utc).isoformat()

    return {
        "raw_text": raw,
        "channel": state.get("channel", "web"),
        "user_key": state.get("user_key", ""),
        "input_type": input_type,
        "timestamp": now,
        "audit_trail": [{
            "layer": "L1_receive",
            "at": now,
            "input_type": input_type,
            "input_length": len(raw),
        }],
    }
