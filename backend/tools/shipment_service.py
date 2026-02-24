"""배송 데이터 조회 서비스.

MVP: backend/data/mock_shipments.json에서 읽기.
Phase 2: 택배사 연동 API로 교체.
데이터 스키마: docs/data-dictionary.md - Table: shipments 참조
"""

from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def get_shipment(order_id: str) -> dict | None:
    """주문 ID로 배송 정보 조회."""
    shipments = _load_json("mock_shipments.json")
    for shipment in shipments:
        if shipment.get("order_id") == order_id:
            return shipment
    return None


def _load_json(filename: str) -> list[dict]:
    filepath = DATA_DIR / filename
    if not filepath.exists():
        return []
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]
