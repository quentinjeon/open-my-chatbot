# 모듈 등록부 (Module Registry)

## 개요

챗봇 시스템의 확장 가능한 모듈 목록.
새 모듈을 추가하거나 교체할 때 이 문서를 먼저 업데이트한다.

## 모듈 분류

| 분류 | 설명 | 위치 |
|------|------|------|
| Layer | 파이프라인 처리 단계 | `backend/layers/` |
| Provider | 데이터 출처 구현체 | `backend/providers/` |
| DataBus | Provider 라우터 | `backend/databus/` |
| Memory | 기억 저장/조회 | `backend/memory/` |
| Tone | 말투 결정 엔진 | `backend/tone/` |

---

## Layer 모듈 (파이프라인)

| 모듈 | 파일 | Phase | 설명 |
|------|------|-------|------|
| L1 질문수신 | `layers/l1_receive.py` | MVP | 입력 파싱 |
| L2 의도분류 | `layers/l2_classify.py` | MVP | 키워드→LLM |
| L3 엔티티추출 | `layers/l3_extract.py` | MVP | 정규식→LLM |
| L4 데이터검색 | `layers/l4_fetch.py` | MVP | DataBus 호출 |
| L5 문맥결합 | `layers/l5_context.py` | MVP | 세션→개인기억 |
| L6 정책/권한 | `layers/l6_policy.py` | MVP | 규칙 기반 |
| L7 이관판단 | `layers/l7_escalation.py` | MVP | 점수 기반 |
| L8 응답구성 | `layers/l8_compose.py` | MVP | ToneEngine 연동 |
| L8.5 응답검증 | `layers/l8_5_validate.py` | Phase 1.5 | 금지표현/오답 체크 |
| L9 클로징UI | `layers/l9_closing.py` | MVP | 채널별 렌더링 |
| graph | `layers/graph.py` | MVP | 파이프라인 오케스트레이터 |

### 레이어 추가 방법
1. `backend/layers/l{N}_{name}.py` 파일 생성
2. `(state: ChatbotState) -> dict` 시그니처 준수
3. `backend/models/state.py`에 State 필드 추가
4. `backend/layers/graph.py`에 노드 등록
5. `docs/layer-spec.md`에 명세 추가
6. 이 문서 업데이트

---

## Provider 모듈 (데이터 출처)

| 모듈 | 파일 | Phase | data_type |
|------|------|-------|-----------|
| JSONProvider | `providers/json_provider.py` | MVP | 전체 (fallback) |
| RDBProvider | `providers/rdb_provider.py` | Phase 2 | orders, shipments 등 |
| VectorStoreProvider | `providers/vector_provider.py` | Phase 2 | faq, response_examples |
| MCPProvider | `providers/mcp_provider.py` | Phase 3 | MCP tool 기반 |
| ExternalAPIProvider | `providers/api_provider.py` | Phase 3 | 설정 기반 |

→ 상세: [docs/provider-spec.md](./provider-spec.md) 참조

### Provider 추가 방법
1. `backend/providers/{name}_provider.py` 생성
2. `BaseProvider` 상속, `query()` + `supports()` 구현
3. `backend/databus/registry.py`에 등록
4. `docs/provider-spec.md`에 명세 추가
5. 이 문서 업데이트

---

## DataBus (라우터)

| 모듈 | 파일 | 설명 |
|------|------|------|
| DataBus | `databus/router.py` | Provider 라우팅 엔진 |
| Registry | `databus/registry.py` | Provider 등록/초기화 |
| BaseProvider | `databus/base.py` | Provider 인터페이스 정의 |
| ProviderResult | `databus/base.py` | 조회 결과 데이터 클래스 |

---

## Memory 모듈 (기억 계층)

| 모듈 | 파일 | Phase | 설명 |
|------|------|-------|------|
| MemoryStore | `memory/store.py` | Phase 1.5 | 기억 저장/조회 인터페이스 |
| JSONMemory | `memory/json_memory.py` | MVP | JSON 파일 기반 기억 |
| RDBMemory | `memory/rdb_memory.py` | Phase 2 | PostgreSQL 기반 기억 |
| Collector | `memory/collector.py` | Phase 1.5 | 상담원 응답 수집기 |
| CorrectionTracker | `memory/correction_tracker.py` | Phase 1.5 | 봇 오답 기록기 |

### 기억의 두 축
- **개인 기억**: 같은 고객(user_key)의 과거 대화 → L5에서 사용
- **집단 지식**: 상담원 우수 응답 + 봇 오답 기록 → L8에서 사용

---

## Tone 모듈 (말투 엔진)

| 모듈 | 파일 | Phase | 설명 |
|------|------|-------|------|
| ToneEngine | `tone/engine.py` | Phase 1.5 | 톤 결정 엔진 |
| ToneRules | `tone/tone_rules.json` | Phase 1.5 | 톤 규칙 데이터 |
| PhraseChecker | `tone/phrase_checker.py` | Phase 1.5 | 금지/필수 표현 검증 |

### 톤 타입
- informative, polite, warm, empathetic, apologetic, deep_apology, concise

---

## 의존 관계 다이어그램

```
L1 → L2 → L3 → L4 → L5 → L6 → L7 → L8 → L8.5 → L9
                 │         │                │
                 ▼         ▼                ▼
              DataBus   Memory          ToneEngine
                 │     (개인기억)      (톤 결정)
                 ▼         │                │
           Providers    Memory          PhraseChecker
          (JSON/RDB/   (집단지식)       (금지/필수)
           Vector/
           MCP/API)
```
