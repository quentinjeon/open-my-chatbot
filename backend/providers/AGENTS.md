# backend/providers/ — 데이터 Provider 구현체

## 역할
실제 데이터를 가져오는 구현체들. DataBus에 의해 호출된다.
모든 Provider는 `databus/base.py`의 `BaseProvider`를 상속.

## 파일 구조
| 파일 | Phase | 설명 |
|------|-------|------|
| `json_provider.py` | MVP | JSON 파일 기반. fallback 역할 |
| `rdb_provider.py` | Phase 2 | PostgreSQL 연동 (SQLAlchemy async) |
| `vector_provider.py` | Phase 2 | Chroma/Pinecone 연동 (RAG) |
| `mcp_provider.py` | Phase 3 | MCP 서버 호출 |
| `api_provider.py` | Phase 3 | 외부 REST/GraphQL API 호출 |

## 새 Provider 추가 방법
1. 이 폴더에 `{name}_provider.py` 파일 생성
2. `BaseProvider` 상속 → `query()`, `supports()` 구현
3. `backend/databus/registry.py`에 등록
4. `docs/provider-spec.md` 업데이트
5. `docs/module-registry.md` 업데이트

## 핵심 규칙
- `query()` 메서드는 반드시 `ProviderResult`를 반환
- 예외는 내부에서 처리하고 `ProviderResult(error=...)` 반환
- Layer 코드는 절대 수정하지 않음

## 참조 문서
- `docs/provider-spec.md` — Provider 인터페이스 명세
- `docs/module-registry.md` — 모듈 등록부
