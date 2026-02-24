"""기억 저장소 인터페이스.

개인 기억(같은 고객 과거 대화)과 집단 지식(상담원 응답 사례, 봇 오답 기록)을 관리.
명세: docs/data-dictionary.md - Memory 데이터 섹션 참조
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ConversationSummary:
    """과거 대화 세션 요약."""
    conversation_id: str
    intent: str | None = None
    resolution: str | None = None
    handled_by: str = "bot"
    summary: str | None = None
    started_at: str = ""
    message_count: int = 0


@dataclass
class ResponseExample:
    """상담원 우수 응답 사례."""
    example_id: str
    intent: str
    question_pattern: str
    agent_response: str
    quality_score: float = 0.0


@dataclass
class ResponseCorrection:
    """봇 오답 기록."""
    correction_id: str
    intent: str
    question_pattern: str
    bot_response: str
    agent_correction: str
    error_type: str = "사실오류"


class MemoryStore(ABC):
    """기억 저장소 인터페이스. JSON/RDB 구현체가 상속."""

    # --- 개인 기억 ---

    @abstractmethod
    async def get_conversations(self, user_key: str, limit: int = 5) -> list[ConversationSummary]:
        """같은 고객의 과거 대화 세션 목록 조회."""
        ...

    @abstractmethod
    async def save_conversation(self, user_key: str, conversation: ConversationSummary) -> None:
        """대화 세션 저장."""
        ...

    @abstractmethod
    async def get_messages(self, conversation_id: str) -> list[dict]:
        """특정 대화의 메시지 목록 조회."""
        ...

    @abstractmethod
    async def save_message(self, conversation_id: str, message: dict) -> None:
        """메시지 저장."""
        ...

    # --- 집단 지식 ---

    @abstractmethod
    async def get_similar_examples(self, intent: str, question: str, limit: int = 3) -> list[ResponseExample]:
        """유사 질문에 대한 상담원 우수 응답 사례 검색."""
        ...

    @abstractmethod
    async def save_example(self, example: ResponseExample) -> None:
        """상담원 응답 사례 저장."""
        ...

    @abstractmethod
    async def get_corrections(self, intent: str, limit: int = 5) -> list[ResponseCorrection]:
        """봇 오답 기록 조회. 같은 실수 반복 방지용."""
        ...

    @abstractmethod
    async def save_correction(self, correction: ResponseCorrection) -> None:
        """봇 오답 기록 저장."""
        ...
