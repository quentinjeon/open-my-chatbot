"""JSON 파일 기반 데이터 Provider (MVP).

backend/data/ 폴더의 JSON 파일에서 데이터를 읽는다.
Phase 2에서 RDB/VectorStore Provider가 추가되면 fallback 역할.
명세: docs/provider-spec.md - JSONProvider 참조
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from databus.base import BaseProvider, ProviderResult

DATA_DIR = Path(__file__).parent.parent / "data"

_DATA_TYPE_FILE_MAP = {
    "event_rules": "event_rules.json",
    "return_policy": "return_policy.json",
    "templates": "templates.json",
    "incidents": "incidents.json",
    "faq_guides": "faq_guides.json",
    "orders": "mock_orders.json",
    "order_items": "mock_order_items.json",
    "shipments": "mock_shipments.json",
    "coupons": "mock_coupons.json",
}


class JSONProvider(BaseProvider):
    """JSON 파일 기반 데이터 Provider."""

    def __init__(self, data_dir: str | Path | None = None) -> None:
        self._data_dir = Path(data_dir) if data_dir else DATA_DIR

    def supports(self, data_type: str) -> bool:
        return data_type in _DATA_TYPE_FILE_MAP

    async def query(self, data_type: str, params: dict) -> ProviderResult:
        filename = _DATA_TYPE_FILE_MAP.get(data_type)
        if not filename:
            return ProviderResult(error=f"Unknown data_type: {data_type}")

        filepath = self._data_dir / filename
        if not filepath.exists():
            return ProviderResult(source=f"json:{data_type}", found=False)

        raw = _load_json(filepath)

        if data_type == "incidents":
            active = [i for i in raw if i.get("status") != "복구"]
            return ProviderResult(
                data=active[0] if active else None,
                source=f"json:{data_type}",
                freshness="static",
                found=bool(active),
            )

        if data_type == "event_rules":
            now = datetime.now(timezone.utc).isoformat()
            filtered = [
                r for r in raw
                if r.get("start_at", "") <= now <= r.get("end_at", "9999-12-31")
            ]
            event_name = params.get("event_name")
            if event_name:
                filtered = [r for r in filtered if event_name in r.get("event_name", "")]
            return ProviderResult(
                data=filtered,
                source=f"json:{data_type}",
                freshness="static",
                found=bool(filtered),
            )

        if data_type == "return_policy":
            reason = params.get("reason_type")
            if reason:
                filtered = [p for p in raw if p.get("reason_type") == reason]
                return ProviderResult(data=filtered, source=f"json:{data_type}", freshness="static", found=bool(filtered))
            return ProviderResult(data=raw, source=f"json:{data_type}", freshness="static", found=bool(raw))

        if data_type == "templates":
            intent = params.get("intent")
            tone = params.get("tone", "polite")
            if intent:
                for t in raw:
                    if t.get("intent_type") == intent and t.get("tone") == tone:
                        return ProviderResult(data=t, source=f"json:{data_type}", freshness="static", found=True)
                for t in raw:
                    if t.get("intent_type") == intent:
                        return ProviderResult(data=t, source=f"json:{data_type}", freshness="static", found=True)
            return ProviderResult(data=None, source=f"json:{data_type}", freshness="static", found=False)

        key_field = params.get("key_field")
        key_value = params.get("key_value")
        if key_field and key_value:
            matches = [item for item in raw if str(item.get(key_field, "")) == str(key_value)]
            if data_type in ("orders", "shipments") and matches:
                return ProviderResult(data=matches[0], source=f"json:{data_type}", freshness="static", found=True)
            return ProviderResult(data=matches, source=f"json:{data_type}", freshness="static", found=bool(matches))

        return ProviderResult(data=raw, source=f"json:{data_type}", freshness="static", found=bool(raw))


def _load_json(filepath: Path) -> list[dict]:
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else [data]
