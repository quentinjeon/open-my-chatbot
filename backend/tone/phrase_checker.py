"""금지/필수 표현 검증기.

L8.5 응답 검증 레이어에서 사용.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class CheckResult:
    passed: bool = True
    issues: list[str] = field(default_factory=list)


class PhraseChecker:
    """금지 표현 / 필수 표현 검증."""

    def check(
        self,
        text: str,
        forbidden_phrases: list[str],
        required_phrases: list[str],
    ) -> CheckResult:
        result = CheckResult()

        for phrase in forbidden_phrases:
            if phrase in text:
                result.passed = False
                result.issues.append(f"금지 표현 사용: '{phrase}'")

        for phrase in required_phrases:
            if phrase not in text:
                result.passed = False
                result.issues.append(f"필수 표현 누락: '{phrase}'")

        return result
