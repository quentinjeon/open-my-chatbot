"""DataBus 기본 인터페이스.

모든 Provider는 BaseProvider를 상속해야 한다.
명세: docs/provider-spec.md 참조
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ProviderResult:
    """Provider 조회 결과."""

    data: dict | list | None = None
    source: str = ""
    freshness: str = "static"
    found: bool = False
    error: str | None = None


class BaseProvider(ABC):
    """데이터 Provider 기본 인터페이스.

    모든 Provider는 이 클래스를 상속하고
    query()와 supports()를 구현해야 한다.
    """

    @abstractmethod
    async def query(self, data_type: str, params: dict) -> ProviderResult:
        ...

    @abstractmethod
    def supports(self, data_type: str) -> bool:
        ...
