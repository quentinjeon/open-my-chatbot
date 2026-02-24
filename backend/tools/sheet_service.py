"""Sheet 데이터 조회 서비스.

backend/data/ 폴더의 JSON 파일에서 운영 데이터를 읽는다.
데이터 스키마: docs/data-dictionary.md - Sheet 영역 참조
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def get_active_incidents() -> dict | None:
    """현재 진행 중인 장애/공지 조회. 복구된 건은 제외."""
    incidents = _load_json("incidents.json")
    active = [i for i in incidents if i.get("status") != "복구"]
    return active[0] if active else None


def get_event_rules(event_name: str | None = None) -> list[dict]:
    """현재 유효한 이벤트 규칙 조회."""
    rules = _load_json("event_rules.json")
    now = datetime.now(timezone.utc).isoformat()

    active = []
    for rule in rules:
        start = rule.get("start_at", "")
        end = rule.get("end_at", "9999-12-31")
        if start <= now <= end:
            if event_name and event_name not in rule.get("event_name", ""):
                continue
            active.append(rule)

    return active


def get_return_policy(reason_type: str | None = None) -> list[dict]:
    """교환/반품 정책 조회. reason_type으로 필터 가능."""
    policies = _load_json("return_policy.json")
    if reason_type:
        return [p for p in policies if p.get("reason_type") == reason_type]
    return policies


def get_template(intent: str, sub_intent: str | None = None, tone: str = "polite") -> dict | None:
    """상담 템플릿 조회."""
    templates = _load_json("templates.json")
    for t in templates:
        if t.get("intent_type") == intent:
            if sub_intent and t.get("sub_intent") != sub_intent:
                continue
            if t.get("tone") == tone:
                return t
    # tone 무시하고 intent만 매칭
    for t in templates:
        if t.get("intent_type") == intent:
            return t
    return None


def _load_json(filename: str) -> list[dict]:
    """JSON 파일 로드. 파일 없으면 빈 리스트 반환."""
    filepath = DATA_DIR / filename
    if not filepath.exists():
        return []
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]
