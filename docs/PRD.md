# 커머스 상담 챗봇 PRD (Product Requirements Document)

## 1. 프로젝트 개요

네이버톡톡 기반 커머스 CS 상담 챗봇.
고객 질문을 받아 데이터 출처(Sheet/Table)를 기반으로 근거 있는 답변을 생성한다.

### 핵심 원칙

- **근거 기반 응답**: 조회된 데이터 없이 답변 생성 금지
- **운영 규칙 우선**: 시스템 데이터보다 예외 정책이 상담 품질을 좌우
- **안전한 이관**: 판단 불가 시 상담사에게 컨텍스트와 함께 이관
- **학습하는 시스템**: 대화가 쌓일수록 응답 품질이 향상됨
- **모듈화**: 레이어, 데이터 출처, 외부 연동이 독립적으로 교체/추가 가능

## 2. 기술 스택

| 영역 | 기술 | 비고 |
|------|------|------|
| Backend | Python 3.12, FastAPI | API 서버 |
| Agent | LangGraph | 레이어 상태 그래프 |
| Frontend | Next.js 14 (App Router) | 채팅 UI + 관리자 화면 |
| 스타일 | Tailwind CSS, shadcn/ui | 컴포넌트 라이브러리 |
| LLM | OpenAI GPT-4o | 의도분류, 엔티티 추출, 응답 생성 |
| RDB | JSON 파일 (MVP) → PostgreSQL (Phase 2) | 주문/배송/쿠폰 등 |
| VectorStore | — (MVP) → Chroma (Phase 2) | RAG, 유사 응답 검색 |
| 외부 연동 | — (MVP) → MCP / API (Phase 3) | 택배조회, 결제조회 등 |

## 3. 사용자

### 고객 (Customer)
- 네이버톡톡을 통해 상담하는 쇼핑몰 구매자
- 배송, 쿠폰, 반품 등 문의

### 운영자 (Operator)
- 이벤트 규칙, 정책, 템플릿을 관리하는 CS/운영팀
- 관리자 화면(admin)으로 접근

## 4. 핵심 기능

### 4.1 고객 채팅 (MVP)
- 질문 입력 → 파이프라인 처리 → 응답
- 지원 Intent: shipping, coupon, return
- 본인확인 필요 시 입력 폼 제공
- 상담사 이관 판단 (에스컬레이션 엔진)
- 말풍선 + 빠른선택 버튼 + 입력폼 UI

### 4.2 기억 계층 (Phase 1.5)
- **개인 기억**: 동일 고객의 과거 대화 저장/조회, 맥락 유지
- **집단 지식**: 상담원 우수 응답 수집, 오답 기록/방지

### 4.3 말투 엔진 (Phase 1.5)
- 7가지 톤 타입 (informative/polite/warm/empathetic/apologetic/deep_apology/concise)
- 금지 표현 / 필수 표현 규칙
- 고객 감정, 반복 여부, 대화 턴 수 등 종합 판단

### 4.4 응답 검증 (Phase 1.5)
- L8.5 검증 레이어: 금지 표현, 사실 정합성, 오답 패턴, 톤 일관성 체크

### 4.5 관리자 화면 (Phase 2)
- 이벤트/프로모션 규칙 CRUD
- 교환/반품 정책 편집
- 상담 템플릿 관리
- 장애/공지 등록
- 상담 로그(감사 추적) 조회

### 4.6 데이터 출처 확장 (Phase 2~3)
- RDB 연동 (PostgreSQL)
- VectorStore 연동 (Chroma) — RAG
- MCP 서버 연동 (택배조회, 결제조회 등)
- 외부 API 연동 (네이버 커머스 API 등)

## 5. 아키텍처 계층

| 계층 | 역할 | 위치 |
|------|------|------|
| 실행 계층 | 파이프라인 (레이어 L1~L9) | `backend/layers/` |
| 데이터 계층 | 데이터 조회 추상화 | `backend/providers/` + `backend/databus/` |
| 기억 계층 | 개인 기억 + 집단 지식 | `backend/memory/` |
| 말투 계층 | 톤 결정 + 표현 규칙 | `backend/tone/` |
| 정적 데이터 | 운영팀 관리 JSON | `backend/data/` |

→ 상세: [docs/module-registry.md](./module-registry.md) 참조

## 6. 처리 파이프라인

→ 상세: [docs/layer-spec.md](./layer-spec.md) 참조

| # | 레이어 | 핵심 역할 |
|---|--------|-----------|
| L1 | 질문 수신 | 입력 파싱, 채널 식별 |
| L2 | 의도분류 | LLM 기반 intent 분류 |
| L3 | 엔티티 추출 | 주문번호/상품명/감정 추출 |
| L4 | 데이터 검색 | DataBus를 통한 Provider 조회 |
| L5 | 대화 문맥 결합 | 개인 기억 + 감정 분석 |
| L6 | 정책/권한 판단 | 본인확인/장애/민감정보 체크 |
| L7 | 상담원 이관 판단 | 점수 기반 에스컬레이션 |
| L8 | 응답 구성 | 말투 엔진 + 집단 지식 + 템플릿 |
| L8.5 | 응답 검증 | 금지 표현/사실 정합성/오답 패턴 체크 |
| L9 | 클로징 UI | 채널별 렌더링 |

## 7. 데이터 구조

→ 상세: [docs/data-dictionary.md](./data-dictionary.md) 참조

- **Sheet (운영 지식)**: 이벤트 규칙, 반품 정책, FAQ 가이드, 장애 공지, 상담 템플릿, 톤 규칙
- **Table (시스템 데이터)**: users, orders, order_items, shipments, payments, coupons
- **Memory (기억 데이터)**: conversation_history, conversation_messages, response_examples, response_corrections
- **Property Set**: Intent별 최소 속성 묶음

## 8. 데이터 출처

→ 상세: [docs/provider-spec.md](./provider-spec.md) 참조

모든 데이터 조회는 DataBus → Provider 구조로 추상화.
L4는 "어디서 가져오는지" 모르고, "무슨 데이터가 필요한지"만 요청.

## 9. API 목록

→ 상세: [docs/api-spec.md](./api-spec.md) 참조

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| /chat/query | POST | 고객 질문 처리 (메인) |
| /context/user | GET | 고객 정보 조회 |
| /context/order | GET | 주문 정보 조회 |
| /admin/* | CRUD | 관리자 기능 (Phase 2) |
| /admin/logs | GET | 감사 로그 조회 |

## 10. 비기능 요구사항

| 항목 | 기준 |
|------|------|
| 응답 시간 | 3초 이내 (LLM 호출 포함) |
| 감사 로그 | 모든 응답에 데이터 출처/템플릿 버전 기록 |
| 환각 방지 | facts 비어있으면 답변 생성 금지 |
| 본인확인 | 민감정보 조회 전 필수 |
| 이관 품질 | handoff_payload에 요약/조회결과/추천액션 포함 |
| 모듈화 | 레이어/Provider 추가 시 기존 코드 변경 최소화 |

## 11. 마일스톤

| Phase | 범위 | 목표 |
|-------|------|------|
| MVP | 채팅 + 3개 Intent + Mock 데이터 | 파이프라인 검증 |
| Phase 1.5 | 기억 계층 + 말투 엔진 + 응답 검증 | 응답 품질 향상 |
| Phase 2 | 관리자 화면 + RDB + VectorStore(RAG) | 운영 가능 수준 |
| Phase 3 | 네이버톡톡 연동 + MCP + Agent 모드 | 실서비스 |

## 12. 기능별 PRD

신규 기능 개발 시 `docs/prd/{번호}-{기능명}.md`에 상세 PRD를 작성한다.

→ 작성 가이드: [docs/prd/README.md](./prd/README.md) 참조

## 13. 문서 체계

| 문서 | 역할 | 변경 시점 |
|------|------|----------|
| PRD.md (이 문서) | 프로젝트 전체 정의 | 범위/Phase 변경 시 |
| prd/*.md | 기능별 개발 요청서 | 기능 추가 시 |
| data-dictionary.md | 데이터 구조 정의 | 테이블/필드 변경 시 |
| layer-spec.md | 레이어 처리 명세 | 레이어 추가/변경 시 |
| query-mapping.md | 질문→데이터 매핑 | 응답 로직 변경 시 |
| provider-spec.md | 데이터 출처 명세 | DB/API 추가/교체 시 |
| module-registry.md | 모듈 등록부 | 모듈 추가/교체 시 |
| api-spec.md | API 인터페이스 | API 변경 시 |
