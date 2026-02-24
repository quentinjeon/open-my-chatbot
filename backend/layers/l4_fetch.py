"""L4. 데이터 검색 레이어

Intent에 따라 Sheet(정적 데이터) / Table(시스템 데이터)을 조회한다.
조회 매핑: docs/query-mapping.md 참조
데이터 구조: docs/data-dictionary.md 참조
"""

from __future__ import annotations

from datetime import datetime, timezone

from models.state import ChatbotState
from tools.sheet_service import get_active_incidents, get_event_rules, get_return_policy
from tools.order_service import get_order, get_order_items
from tools.shipment_service import get_shipment
from tools.coupon_service import get_user_coupons


def l4_fetch(state: ChatbotState) -> dict:
    intent = state.get("intent", "other")
    entities = state.get("entities", {})
    user_key = state.get("user_key", "")
    now = datetime.now(timezone.utc).isoformat()

    facts: dict = {}
    sources: list[dict] = []
    missing: list[str] = []

    # 항상: 장애/공지 확인
    incident = _safe_call(get_active_incidents)
    if incident:
        facts["active_incident"] = incident
        sources.append({"type": "Sheet", "name": "incidents", "at": now})

    # Intent별 조회 (docs/query-mapping.md 기준)
    if intent == "shipping":
        _fetch_shipping(entities, facts, sources, missing, now)
    elif intent == "coupon":
        _fetch_coupon(entities, user_key, facts, sources, missing, now)
    elif intent == "return":
        _fetch_return(entities, facts, sources, missing, now)

    return {
        "facts": facts,
        "missing_fields": missing,
        "data_freshness": {s["name"]: "now" for s in sources},
        "source_trace": sources,
        "active_incident": incident,
        "audit_trail": state.get("audit_trail", []) + [{
            "layer": "L4_fetch",
            "at": now,
            "sources": [s["name"] for s in sources],
            "missing": missing,
        }],
    }


def _fetch_shipping(
    entities: dict, facts: dict, sources: list, missing: list, now: str
) -> None:
    order_number = entities.get("order_number")
    if not order_number:
        missing.append("order_number")
        return

    order = _safe_call(get_order, order_number)
    if order:
        facts["order"] = order
        sources.append({"type": "Table", "name": "orders", "at": now})

        shipment = _safe_call(get_shipment, order.get("order_id", ""))
        if shipment:
            facts["shipment"] = shipment
            sources.append({"type": "Table", "name": "shipments", "at": now})
        else:
            missing.append("shipment")
    else:
        missing.append("order")


def _fetch_coupon(
    entities: dict, user_key: str, facts: dict, sources: list, missing: list, now: str
) -> None:
    event_rules = _safe_call(get_event_rules)
    if event_rules is not None:
        facts["event_rules"] = event_rules
        sources.append({"type": "Sheet", "name": "event_rules", "at": now})

    user_coupons = _safe_call(get_user_coupons, user_key)
    if user_coupons is not None:
        facts["user_coupons"] = user_coupons
        sources.append({"type": "Table", "name": "user_coupons", "at": now})


def _fetch_return(
    entities: dict, facts: dict, sources: list, missing: list, now: str
) -> None:
    order_number = entities.get("order_number")
    if not order_number:
        missing.append("order_number")
        return

    order = _safe_call(get_order, order_number)
    if order:
        facts["order"] = order
        sources.append({"type": "Table", "name": "orders", "at": now})

        items = _safe_call(get_order_items, order.get("order_id", ""))
        if items:
            facts["order_items"] = items
            sources.append({"type": "Table", "name": "order_items", "at": now})

    reason_type = entities.get("reason_type")
    policy = _safe_call(get_return_policy, reason_type)
    if policy:
        facts["return_policy"] = policy
        sources.append({"type": "Sheet", "name": "return_policy", "at": now})


def _safe_call(func, *args, **kwargs):
    """데이터 조회 실패 시 None 반환. 파이프라인 중단 방지."""
    try:
        return func(*args, **kwargs)
    except Exception:
        return None
