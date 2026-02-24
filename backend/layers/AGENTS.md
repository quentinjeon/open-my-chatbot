# Layers 폴더 안내

파이프라인 레이어 노드가 파일별로 분리되어 있습니다.
각 레이어는 LangGraph StateGraph의 독립된 노드(함수)입니다.

## 파일 목록

| 파일 | 레이어 | 핵심 역할 | 의존 모듈 |
|------|--------|-----------|----------|
| l1_receive.py | L1 질문 수신 | 입력 파싱, 채널 식별 | — |
| l2_classify.py | L2 의도분류 | LLM 기반 intent 분류 | — |
| l3_extract.py | L3 엔티티 추출 | 주문번호/상품명/감정 추출 | — |
| l4_fetch.py | L4 데이터 검색 | DataBus를 통한 조회 | `databus/` |
| l5_context.py | L5 문맥 결합 | 대화 이력 + 감정 분석 | `memory/` (개인 기억) |
| l6_policy.py | L6 정책 판단 | 본인확인/권한/장애 체크 | — |
| l7_escalation.py | L7 이관 판단 | 점수 기반 상담원 이관 결정 | — |
| l8_compose.py | L8 응답 구성 | 톤 결정 + 집단 지식 + 템플릿 | `tone/`, `memory/` (집단 지식) |
| l8_5_validate.py | L8.5 응답 검증 | 금지 표현/오답 패턴 체크 | `tone/` |
| l9_closing.py | L9 클로징 UI | 채널별 렌더링 페이로드 | `memory/` (기억 저장) |
| graph.py | 그래프 조립 | 위 노드들을 LangGraph로 연결 | — |

## 규칙

- 모든 함수 시그니처: `def lN_name(state: ChatbotState) -> dict`
- 반환값은 ChatbotState의 일부 필드만 포함 (LangGraph가 merge)
- audit_trail 로그 추가 필수
- 외부 호출 실패 시 예외를 던지지 않고 missing_fields에 기록

## 새 레이어 추가 방법
1. `l{N}_{name}.py` 파일 생성
2. `(state: ChatbotState) -> dict` 시그니처 준수
3. `models/state.py`에 필요한 State 필드 추가
4. `graph.py`에 노드 등록
5. `docs/layer-spec.md`에 명세 추가
6. `docs/module-registry.md` 업데이트

## 참조 문서

- 레이어 상세 명세: `docs/layer-spec.md`
- 조회 매핑: `docs/query-mapping.md`
- 데이터 구조: `docs/data-dictionary.md`
- Provider 명세: `docs/provider-spec.md`
