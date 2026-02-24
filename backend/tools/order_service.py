"""주문 데이터 조회 서비스.

MVP: backend/data/mock_orders.json에서 읽기.
Phase 2: OMS / 쇼핑몰 DB API로 교체.
데이터 스키마: docs/data-dictionary.md - Table: orders 참조
"""

from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def get_order(order_number: str) -> dict | None:
    """주문번호로 주문 조회."""
    orders = _load_json("mock_orders.json")
    for order in orders:
        if order.get("order_number") == order_number:
            return order
    return None


def get_order_items(order_id: str) -> list[dict]:
    """주문 ID로 주문 상품 목록 조회."""
    items = _load_json("mock_order_items.json")
    return [item for item in items if item.get("order_id") == order_id]


def _load_json(filename: str) -> list[dict]:
    filepath = DATA_DIR / filename
    if not filepath.exists():
        return []
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]
