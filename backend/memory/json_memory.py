"""JSON 파일 기반 기억 저장소 (MVP).

Phase 2에서 RDB 기반 구현체로 교체 예정.
"""

from __future__ import annotations

import json
from pathlib import Path

from memory.store import MemoryStore, ConversationSummary, ResponseExample, ResponseCorrection

MEMORY_DIR = Path(__file__).parent.parent / "data" / "memory"


class JSONMemoryStore(MemoryStore):
    """JSON 파일 기반 기억 저장소."""

    def __init__(self, memory_dir: str | Path | None = None) -> None:
        self._dir = Path(memory_dir) if memory_dir else MEMORY_DIR
        self._dir.mkdir(parents=True, exist_ok=True)

    # --- 개인 기억 ---

    async def get_conversations(self, user_key: str, limit: int = 5) -> list[ConversationSummary]:
        data = self._load("conversations.json")
        user_convs = [c for c in data if c.get("user_key") == user_key]
        user_convs.sort(key=lambda x: x.get("started_at", ""), reverse=True)
        return [
            ConversationSummary(
                conversation_id=c["conversation_id"],
                intent=c.get("intent"),
                resolution=c.get("resolution"),
                handled_by=c.get("handled_by", "bot"),
                summary=c.get("summary"),
                started_at=c.get("started_at", ""),
                message_count=c.get("message_count", 0),
            )
            for c in user_convs[:limit]
        ]

    async def save_conversation(self, user_key: str, conversation: ConversationSummary) -> None:
        data = self._load("conversations.json")
        entry = {
            "user_key": user_key,
            "conversation_id": conversation.conversation_id,
            "intent": conversation.intent,
            "resolution": conversation.resolution,
            "handled_by": conversation.handled_by,
            "summary": conversation.summary,
            "started_at": conversation.started_at,
            "message_count": conversation.message_count,
        }
        data.append(entry)
        self._save("conversations.json", data)

    async def get_messages(self, conversation_id: str) -> list[dict]:
        data = self._load("messages.json")
        return [m for m in data if m.get("conversation_id") == conversation_id]

    async def save_message(self, conversation_id: str, message: dict) -> None:
        data = self._load("messages.json")
        message["conversation_id"] = conversation_id
        data.append(message)
        self._save("messages.json", data)

    # --- 집단 지식 ---

    async def get_similar_examples(self, intent: str, question: str, limit: int = 3) -> list[ResponseExample]:
        data = self._load("response_examples.json")
        matched = [e for e in data if e.get("intent") == intent]
        matched.sort(key=lambda x: x.get("quality_score", 0), reverse=True)
        return [
            ResponseExample(
                example_id=e["example_id"],
                intent=e["intent"],
                question_pattern=e["question_pattern"],
                agent_response=e["agent_response"],
                quality_score=e.get("quality_score", 0),
            )
            for e in matched[:limit]
        ]

    async def save_example(self, example: ResponseExample) -> None:
        data = self._load("response_examples.json")
        data.append({
            "example_id": example.example_id,
            "intent": example.intent,
            "question_pattern": example.question_pattern,
            "agent_response": example.agent_response,
            "quality_score": example.quality_score,
        })
        self._save("response_examples.json", data)

    async def get_corrections(self, intent: str, limit: int = 5) -> list[ResponseCorrection]:
        data = self._load("response_corrections.json")
        matched = [c for c in data if c.get("intent") == intent]
        return [
            ResponseCorrection(
                correction_id=c["correction_id"],
                intent=c["intent"],
                question_pattern=c["question_pattern"],
                bot_response=c["bot_response"],
                agent_correction=c["agent_correction"],
                error_type=c.get("error_type", "사실오류"),
            )
            for c in matched[:limit]
        ]

    async def save_correction(self, correction: ResponseCorrection) -> None:
        data = self._load("response_corrections.json")
        data.append({
            "correction_id": correction.correction_id,
            "intent": correction.intent,
            "question_pattern": correction.question_pattern,
            "bot_response": correction.bot_response,
            "agent_correction": correction.agent_correction,
            "error_type": correction.error_type,
        })
        self._save("response_corrections.json", data)

    # --- 내부 유틸 ---

    def _load(self, filename: str) -> list[dict]:
        filepath = self._dir / filename
        if not filepath.exists():
            return []
        with open(filepath, encoding="utf-8") as f:
            return json.load(f)

    def _save(self, filename: str, data: list[dict]) -> None:
        filepath = self._dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
