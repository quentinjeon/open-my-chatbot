"""말투 결정 엔진 (ToneEngine).

고객 감정, 반복 여부, 대화 턴 수, 이력 등을 종합해 톤을 결정한다.
명세: docs/layer-spec.md - L8 톤 결정 섹션 참조
"""

from __future__ import annotations

import json
from pathlib import Path

TONE_RULES_PATH = Path(__file__).parent / "tone_rules.json"

TONE_TYPES = [
    "informative",
    "polite",
    "warm",
    "empathetic",
    "apologetic",
    "deep_apology",
    "concise",
]


class ToneEngine:
    """톤 결정 엔진."""

    def __init__(self, rules_path: str | Path | None = None) -> None:
        path = Path(rules_path) if rules_path else TONE_RULES_PATH
        self._rules = self._load_rules(path)

    def decide_tone(
        self,
        sentiment: str = "neutral",
        repeat_issue: bool = False,
        turn_count: int = 1,
        has_unresolved_history: bool = False,
        keywords: list[str] | None = None,
    ) -> str:
        """종합적으로 톤을 결정한다."""
        if keywords and any(k in ("간단히", "짧게", "빨리") for k in keywords):
            return "concise"

        if sentiment == "escalated" and repeat_issue:
            return "deep_apology"

        if sentiment == "escalated":
            return "apologetic"

        if sentiment == "negative" and repeat_issue:
            return "deep_apology"

        if sentiment == "negative":
            return "empathetic"

        if has_unresolved_history:
            return "empathetic"

        if turn_count <= 1 and sentiment in ("positive", "neutral"):
            return "informative"

        if sentiment == "positive":
            return "warm"

        return "polite"

    def get_tone_rules(self, tone_type: str) -> dict:
        """특정 톤 타입의 규칙 반환."""
        for rule in self._rules:
            if rule.get("tone_type") == tone_type:
                return rule
        return {}

    def get_forbidden_phrases(self, tone_type: str) -> list[str]:
        rules = self.get_tone_rules(tone_type)
        return rules.get("forbidden_phrases", [])

    def get_required_phrases(self, tone_type: str) -> list[str]:
        rules = self.get_tone_rules(tone_type)
        return rules.get("required_phrases", [])

    @staticmethod
    def _load_rules(path: Path) -> list[dict]:
        if not path.exists():
            return []
        with open(path, encoding="utf-8") as f:
            return json.load(f)
