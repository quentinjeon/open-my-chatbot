# 데이터 Provider 명세 (Provider Specification)

## 개요

모든 외부 데이터 조회는 **Provider → DataBus → Layer** 구조로 추상화한다.
L4(데이터 검색 레이어)는 DataBus에 요청만 보내고, 실제 데이터가 어디서 오는지 모른다.

이 구조 덕분에 JSON → RDB → VectorStore → MCP → 외부 API 전환 시
**L4 코드를 수정하지 않아도 된다.**

## 아키텍처

```
L4 데이터검색
    │
    ▼
DataBus  (backend/databus/router.py)
    │
    ├── JSONProvider      (backend/providers/json_provider.py)     ← MVP
    ├── RDBProvider       (backend/providers/rdb_provider.py)      ← Phase 2
    ├── VectorStoreProvider (backend/providers/vector_provider.py) ← Phase 2
    ├── MCPProvider       (backend/providers/mcp_provider.py)      ← Phase 3
    └── ExternalAPIProvider (backend/providers/api_provider.py)    ← Phase 3
```

## Provider 인터페이스

모든 Provider는 동일한 인터페이스를 구현한다.

```python
from abc import ABC, abstractmethod

class BaseProvider(ABC):
    """데이터 Provider 기본 인터페이스"""

    @abstractmethod
    async def query(self, data_type: str, params: dict) -> ProviderResult:
        """
        Args:
            data_type: 조회할 데이터 종류 (예: "orders", "event_rules", "shipments")
            params: 조회 조건 (예: {"order_number": "ORD-001"})

        Returns:
            ProviderResult(data=..., source=..., freshness=..., found=...)
        """
        ...

    @abstractmethod
    def supports(self, data_type: str) -> bool:
        """이 Provider가 해당 data_type을 처리할 수 있는지"""
        ...
```

## ProviderResult 구조

```python
@dataclass
class ProviderResult:
    data: dict | list | None     # 조회된 데이터
    source: str                  # 출처 식별자 (예: "json:mock_orders", "rdb:orders")
    freshness: str               # "realtime" | "cached" | "static"
    found: bool                  # 데이터 존재 여부
    error: str | None = None     # 오류 메시지
```

## DataBus 동작

```python
class DataBus:
    """Provider 라우터. 등록된 Provider 중 적합한 곳에서 데이터를 가져온다."""

    def register(self, provider: BaseProvider, priority: int = 0):
        """Provider 등록. priority 높을수록 우선 사용."""
        ...

    async def query(self, data_type: str, params: dict) -> ProviderResult:
        """등록된 Provider 중 supports()가 True인 것 중 우선순위 높은 것 호출."""
        ...
```

## Provider 등록 (module-registry.md 참조)

### MVP 등록 (Phase 1)

```python
databus = DataBus()
databus.register(JSONProvider(data_dir="backend/data/"), priority=0)
```

### Phase 2 등록 예시

```python
databus = DataBus()
databus.register(RDBProvider(dsn="postgresql://..."), priority=10)
databus.register(VectorStoreProvider(collection="faq"), priority=5)
databus.register(JSONProvider(data_dir="backend/data/"), priority=0)  # fallback
```

### Phase 3 등록 예시

```python
databus = DataBus()
databus.register(MCPProvider(server_url="..."), priority=20)
databus.register(ExternalAPIProvider(config={...}), priority=15)
databus.register(RDBProvider(dsn="postgresql://..."), priority=10)
databus.register(VectorStoreProvider(collection="faq"), priority=5)
databus.register(JSONProvider(data_dir="backend/data/"), priority=0)
```

## 각 Provider 상세

### 1. JSONProvider (MVP)

| 항목 | 값 |
|------|-----|
| 위치 | `backend/providers/json_provider.py` |
| Phase | MVP |
| 지원 data_type | event_rules, return_policy, templates, incidents, faq_guides, orders, order_items, shipments, coupons |
| 특징 | JSON 파일 직접 읽기. 개발/테스트 환경용. |
| freshness | static |

### 2. RDBProvider (Phase 2)

| 항목 | 값 |
|------|-----|
| 위치 | `backend/providers/rdb_provider.py` |
| Phase | Phase 2 |
| 지원 data_type | orders, order_items, shipments, coupons, users, payments |
| 특징 | PostgreSQL 연동. SQLAlchemy async. |
| freshness | realtime |

### 3. VectorStoreProvider (Phase 2)

| 항목 | 값 |
|------|-----|
| 위치 | `backend/providers/vector_provider.py` |
| Phase | Phase 2 |
| 지원 data_type | faq_guides, response_examples |
| 특징 | Chroma/Pinecone. 유사 질문 검색(RAG). |
| freshness | cached |

### 4. MCPProvider (Phase 3)

| 항목 | 값 |
|------|-----|
| 위치 | `backend/providers/mcp_provider.py` |
| Phase | Phase 3 |
| 지원 data_type | MCP 서버에 등록된 모든 tool |
| 특징 | MCP(Model Context Protocol) 서버 호출. 택배 추적, 실시간 재고 등. |
| freshness | realtime |

### 5. ExternalAPIProvider (Phase 3)

| 항목 | 값 |
|------|-----|
| 위치 | `backend/providers/api_provider.py` |
| Phase | Phase 3 |
| 지원 data_type | 설정 파일 기반 동적 등록 |
| 특징 | REST/GraphQL 외부 API 호출. 네이버 커머스 API, PG사 API 등. |
| freshness | realtime |

## 새 Provider 추가 방법

1. `backend/providers/`에 `{name}_provider.py` 파일 생성
2. `BaseProvider`를 상속하여 `query()`, `supports()` 구현
3. `backend/databus/registry.py`에서 등록
4. `docs/module-registry.md`에 기록
5. 테스트 작성 (`backend/tests/providers/`)
6. **L4 코드 변경 불필요**
