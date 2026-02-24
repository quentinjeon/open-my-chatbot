"""쿠폰 데이터 조회 서비스.

MVP: backend/data/mock_coupons.json에서 읽기.
Phase 2: 프로모션 엔진 DB/API로 교체.
데이터 스키마: docs/data-dictionary.md - Table: coupons 참조
"""

from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def get_user_coupons(user_key: str) -> list[dict]:
    """사용자의 쿠폰 목록 조회."""
    coupons = _load_json("mock_coupons.json")
    return [c for c in coupons if c.get("user_key") == user_key]


def _load_json(filename: str) -> list[dict]:
    filepath = DATA_DIR / filename
    if not filepath.exists():
        return []
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]
