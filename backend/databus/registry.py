"""DataBus Provider 등록.

앱 시작 시 이 모듈을 호출하여 Provider를 등록한다.
Phase가 올라가면 여기에 RDB, VectorStore, MCP Provider를 추가.
"""

from __future__ import annotations

from databus.router import DataBus
from providers.json_provider import JSONProvider

_databus: DataBus | None = None


def get_databus() -> DataBus:
    global _databus
    if _databus is None:
        _databus = DataBus()
        _databus.register(JSONProvider(), priority=0)
    return _databus
