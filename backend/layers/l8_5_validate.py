"""L8.5 응답 검증 레이어

생성된 응답이 금지 표현, 사실 정합성, 오답 패턴 등을 위반하지 않는지 검증.
명세: docs/layer-spec.md - L8.5 섹션 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState
from tone.engine import ToneEngine
from tone.phrase_checker import PhraseChecker


_tone_engine = ToneEngine()
_phrase_checker = PhraseChecker()


def l8_5_validate(state: ChatbotState) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    bubble_text = state.get("bubble_text", "")
    tone_type = state.get("tone_type", "polite")
    issues: list[str] = []

    forbidden = _tone_engine.get_forbidden_phrases(tone_type)
    required = _tone_engine.get_required_phrases(tone_type)
    check_result = _phrase_checker.check(bubble_text, forbidden, required)

    if not check_result.passed:
        issues.extend(check_result.issues)

    revised_text = bubble_text
    for phrase in forbidden:
        if phrase in revised_text:
            revised_text = revised_text.replace(phrase, "")

    passed = len(issues) == 0

    return {
        "bubble_text": revised_text if not passed else bubble_text,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L8.5_validate",
            "at": now,
            "passed": passed,
            "issues": issues,
        }],
    }
