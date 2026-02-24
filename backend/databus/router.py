"""DataBus 라우터.

등록된 Provider 중 data_type을 지원하는 Provider를 찾아 호출한다.
우선순위(priority)가 높은 Provider를 먼저 사용.
명세: docs/provider-spec.md 참조
"""

from __future__ import annotations

from databus.base import BaseProvider, ProviderResult


class DataBus:
    """Provider 라우팅 엔진."""

    def __init__(self) -> None:
        self._providers: list[tuple[int, BaseProvider]] = []

    def register(self, provider: BaseProvider, priority: int = 0) -> None:
        self._providers.append((priority, provider))
        self._providers.sort(key=lambda x: x[0], reverse=True)

    async def query(self, data_type: str, params: dict | None = None) -> ProviderResult:
        if params is None:
            params = {}

        for _priority, provider in self._providers:
            if provider.supports(data_type):
                try:
                    return await provider.query(data_type, params)
                except Exception as e:
                    return ProviderResult(error=str(e), source=type(provider).__name__)

        return ProviderResult(
            error=f"No provider supports data_type='{data_type}'",
            source="DataBus",
        )

    def list_providers(self) -> list[dict]:
        return [
            {
                "provider": type(p).__name__,
                "priority": pri,
            }
            for pri, p in self._providers
        ]
