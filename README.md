# open-my-chatbot

네이버톡톡 기반 커머스 CS 상담 챗봇.
데이터 출처(Sheet/Table) 기반 근거 응답 시스템으로, 조회된 데이터 없이는 답변을 생성하지 않는다.

## 핵심 원칙

- **근거 기반 응답**: 조회된 데이터 없이 답변 생성 금지
- **운영 규칙 우선**: 시스템 데이터보다 예외 정책이 상담 품질을 좌우
- **안전한 이관**: 판단 불가 시 상담사에게 컨텍스트와 함께 이관
- **학습하는 시스템**: 대화가 쌓일수록 응답 품질이 향상됨
- **모듈화**: 레이어, 데이터 출처, 외부 연동이 독립적으로 교체/추가 가능

---

## 기술 스택

| 영역 | 기술 | 비고 |
|------|------|------|
| Backend | Python 3.12, FastAPI | API 서버 |
| Agent | LangGraph (StateGraph) | 레이어 상태 그래프 파이프라인 |
| Frontend | Next.js 14 (App Router) | 채팅 UI + 관리자 화면 |
| 스타일 | Tailwind CSS, shadcn/ui | 컴포넌트 라이브러리 |
| LLM | OpenAI GPT-4o | 의도분류, 엔티티 추출, 응답 생성 |
| RDB | JSON 파일 (MVP) → PostgreSQL (Phase 2) | 주문/배송/쿠폰 등 |
| VectorStore | — (MVP) → Chroma (Phase 2) | RAG, 유사 응답 검색 |
| 외부 연동 | — (MVP) → MCP / API (Phase 3) | 택배조회, 결제조회 등 |

---

## 아키텍처 개요

### 5계층 구조

| 계층 | 역할 | 위치 |
|------|------|------|
| 실행 계층 | 파이프라인 (레이어 L1~L9) | `backend/layers/` |
| 데이터 계층 | 데이터 조회 추상화 (DataBus → Provider) | `backend/providers/` + `backend/databus/` |
| 기억 계층 | 개인 기억 + 집단 지식 | `backend/memory/` |
| 말투 계층 | 톤 결정 + 표현 규칙 | `backend/tone/` |
| 정적 데이터 | 운영팀 관리 JSON | `backend/data/` |

### 처리 파이프라인

모든 상담 요청은 9개 레이어를 순차적으로 통과한다.

```
L1 질문수신 → L2 의도분류 → L3 엔티티추출
                                  │
                          ┌───────┴────────┐
                      엔티티 충분        엔티티 부족
                          │                 │
                     L4 데이터검색      입력폼 요청 → L9
                     (DataBus/Provider)
                          │
                     L5 문맥결합 (개인기억 조회)
                          │
                     L6 정책/권한 판단
                          │
                     L7 이관판단 (에스컬레이션 엔진)
                          │
                   ┌──────┴──────┐
               봇 응답      상담사 이관
                   │            │
                   └──────┬─────┘
                          │
                     L8 응답구성 (ToneEngine + 집단지식)
                          │
                    L8.5 응답검증 (금지표현/오답패턴)
                          │
                     L9 클로징UI (기억 저장)
```

| # | 레이어 | 핵심 역할 | 의존 모듈 |
|---|--------|-----------|----------|
| L1 | 질문 수신 | 입력 파싱, 채널 식별 | — |
| L2 | 의도분류 | LLM 기반 intent 분류 | — |
| L3 | 엔티티 추출 | 주문번호/상품명/감정 추출 | — |
| L4 | 데이터 검색 | DataBus를 통한 Provider 조회 | `databus/`, `providers/` |
| L5 | 대화 문맥 결합 | 개인 기억 + 감정 분석 | `memory/` |
| L6 | 정책/권한 판단 | 본인확인/장애/민감정보 체크 | — |
| L7 | 상담원 이관 판단 | 점수 기반 에스컬레이션 | — |
| L8 | 응답 구성 | 말투 엔진 + 집단 지식 + 템플릿 | `tone/`, `memory/` |
| L8.5 | 응답 검증 | 금지 표현/사실 정합성/오답 패턴 체크 | `tone/` |
| L9 | 클로징 UI | 채널별 렌더링, 기억 저장 | `memory/` |

### 모듈 의존 관계

```
api/ → layers/graph.py → layers/l1~l9
                              │
                   L4 → databus/ → providers/
                   L5 → memory/ (개인 기억)
                   L8 → memory/ (집단 지식) + tone/ (톤 결정)
                   L8.5 → tone/ (표현 검증)
```

### DataBus / Provider 구조

L4는 데이터 출처를 직접 알지 못한다. DataBus에 요청을 보내면, 등록된 Provider 중 적합한 것이 호출된다. Provider를 교체하거나 추가해도 L4 코드를 수정할 필요가 없다.

```
L4 → DataBus.query(intent, entities)
       ├→ JSONProvider      (MVP)
       ├→ RDBProvider       (Phase 2)
       ├→ VectorStoreProvider (Phase 2)
       ├→ MCPProvider       (Phase 3)
       └→ ExternalAPIProvider (Phase 3)
```

---

## 프로젝트 구조

```
open-my-chatbot/
├── docs/                      ← 설계 문서 (기준틀)
│   ├── PRD.md                 ← 프로젝트 요구사항 (최상위 기준)
│   ├── prd/                   ← 기능별 개발 요청서
│   │   ├── README.md          ← PRD 작성 가이드 + 템플릿
│   │   └── 001-mvp-chat.md    ← MVP 채팅 파이프라인
│   ├── data-dictionary.md     ← 데이터 구조 정의 (Sheet/Table/Memory/Tone)
│   ├── layer-spec.md          ← 레이어 처리 명세
│   ├── query-mapping.md       ← 질문유형별 데이터 조회 매핑
│   ├── provider-spec.md       ← 데이터 출처 추상화 인터페이스
│   ├── module-registry.md     ← 전체 모듈 목록 + 추가 방법
│   └── api-spec.md            ← REST API 인터페이스
│
├── .cursor/rules/             ← Cursor AI 코딩 규칙 (.mdc)
│   ├── project.mdc            ← 전체 프로젝트 규칙 (모든 파일에 적용)
│   ├── backend.mdc            ← Python 백엔드 코딩 규칙
│   └── frontend.mdc           ← Next.js 프론트엔드 코딩 규칙
│
├── backend/                   ← Python FastAPI 백엔드
│   ├── main.py                ← FastAPI 앱 생성 + uvicorn 실행
│   ├── AGENTS.md              ← 백엔드 구조 안내 (AI용)
│   ├── api/                   ← FastAPI APIRouter 라우터
│   ├── layers/                ← 파이프라인 레이어 노드 (L1~L9 + L8.5)
│   │   ├── graph.py           ← LangGraph StateGraph 조립
│   │   ├── l1_receive.py      ← L1 질문 수신
│   │   ├── l2_classify.py     ← L2 의도분류
│   │   ├── l3_extract.py      ← L3 엔티티 추출
│   │   ├── l4_fetch.py        ← L4 데이터 검색
│   │   ├── l5_context.py      ← L5 문맥 결합
│   │   ├── l6_policy.py       ← L6 정책/권한
│   │   ├── l7_escalation.py   ← L7 이관 판단
│   │   ├── l8_compose.py      ← L8 응답 구성
│   │   ├── l8_5_validate.py   ← L8.5 응답 검증
│   │   ├── l9_closing.py      ← L9 클로징 UI
│   │   └── AGENTS.md
│   ├── providers/             ← DataBus Provider 구현체
│   │   ├── json_provider.py   ← JSON 파일 기반 (MVP)
│   │   └── AGENTS.md
│   ├── databus/               ← Provider 라우팅 엔진
│   │   ├── base.py            ← BaseProvider, ProviderResult 인터페이스
│   │   ├── router.py          ← DataBus 라우팅
│   │   ├── registry.py        ← Provider 등록/초기화
│   │   └── AGENTS.md
│   ├── memory/                ← 기억 계층 (개인 기억 + 집단 지식)
│   │   └── AGENTS.md
│   ├── tone/                  ← 말투 엔진 (톤 결정 + 표현 규칙)
│   │   └── AGENTS.md
│   ├── data/                  ← 운영팀 관리 정적 데이터 (JSON)
│   │   └── AGENTS.md
│   ├── tools/                 ← 레거시 데이터 조회 (providers로 이관 중)
│   │   └── AGENTS.md
│   └── models/                ← Pydantic 모델 (ChatbotState 등)
│
└── frontend/                  ← Next.js 14 프론트엔드
    ├── AGENTS.md              ← 프론트엔드 구조 안내 (AI용)
    ├── app/
    │   ├── chat/              ← 고객 채팅 화면
    │   │   ├── page.tsx
    │   │   ├── components/    ← ChatWindow, MessageBubble, QuickButtons, InputArea
    │   │   ├── hooks/         ← useChat
    │   │   └── AGENTS.md
    │   ├── admin/             ← 운영 관리자 화면 (Phase 2)
    │   │   ├── page.tsx
    │   │   └── AGENTS.md
    │   ├── layout.tsx
    │   ├── page.tsx
    │   └── globals.css
    ├── lib/                   ← 유틸리티, API 클라이언트
    │   ├── api-client.ts
    │   └── utils.ts
    ├── package.json
    ├── tailwind.config.ts
    └── tsconfig.json
```

---

## AI 가이드 설계 (3계층 시스템)

이 프로젝트는 AI(Cursor + Claude)와 협업하기 위한 3계층 가이드 시스템을 갖추고 있다.

### 계층 1: `.cursor/rules/*.mdc` — AI 자동 적용 규칙

Cursor IDE가 파일을 편집할 때 `globs` 패턴에 따라 **자동으로** AI 컨텍스트에 주입하는 규칙 파일이다. `.mdc`는 YAML 프론트매터(`description`, `globs`)가 포함된 Cursor 전용 마크다운이다.

| 파일 | 적용 대상 | 역할 |
|------|----------|------|
| `project.mdc` | `**/*` (모든 파일) | 프로젝트 구조, 문서 참조 원칙, 언어 규칙 |
| `backend.mdc` | `backend/**/*.py` | Python 코딩 규칙, 레이어/Provider 패턴 |
| `frontend.mdc` | `frontend/**/*.{ts,tsx}` | Next.js 컴포넌트/스타일/API 연동 규칙 |

### 계층 2: `AGENTS.md` — 폴더별 맥락 안내

각 폴더에 배치된 AI용 안내 문서. Cursor가 해당 폴더의 파일을 작업할 때 참조한다. 이 프로젝트에는 11개의 AGENTS.md가 배치되어 있다.

```
backend/AGENTS.md              ← 백엔드 전체 구조 + 의존 관계
backend/layers/AGENTS.md       ← 레이어 파일 목록 + 추가 방법
backend/providers/AGENTS.md    ← Provider 구현 규칙
backend/databus/AGENTS.md      ← DataBus 라우팅 규칙
backend/memory/AGENTS.md       ← 기억 계층 구조
backend/tone/AGENTS.md         ← 말투 엔진 구조
backend/data/AGENTS.md         ← 정적 데이터 관리
backend/tools/AGENTS.md        ← 레거시 모듈 안내
frontend/AGENTS.md             ← 프론트엔드 구조
frontend/app/chat/AGENTS.md    ← 채팅 화면 구조
frontend/app/admin/AGENTS.md   ← 관리자 화면 구조
```

### 계층 3: `docs/*.md` — 설계 명세 문서

사람과 AI 모두 참조하는 상세 설계 문서. 코드 작성/수정 전 반드시 관련 문서를 먼저 읽도록 `.mdc` 규칙에서 강제한다.

| 문서 | 역할 | 변경 시점 |
|------|------|----------|
| `PRD.md` | 프로젝트 전체 정의 (최상위 기준) | 범위/Phase 변경 시 |
| `prd/*.md` | 기능별 개발 요청서 | 기능 추가 시 |
| `data-dictionary.md` | Sheet/Table/Memory/Tone 데이터 구조 | 테이블/필드 변경 시 |
| `layer-spec.md` | 9개 레이어 처리 명세 + ChatbotState 정의 | 레이어 추가/변경 시 |
| `query-mapping.md` | Intent별 조회 순서 + 응답 분기 규칙 | 응답 로직 변경 시 |
| `provider-spec.md` | DataBus/Provider 인터페이스 | DB/API 추가/교체 시 |
| `module-registry.md` | 전체 모듈 등록부 + 추가 방법 | 모듈 추가/교체 시 |
| `api-spec.md` | REST API 엔드포인트 정의 | API 변경 시 |

### 3계층의 동작 원리

```
사용자가 backend/layers/l4_fetch.py를 편집할 때:

1. .cursor/rules/project.mdc  → globs: **/*         → 자동 주입
2. .cursor/rules/backend.mdc  → globs: backend/**/*.py → 자동 주입
3. backend/layers/AGENTS.md   → 폴더 안내            → 참조
4. docs/layer-spec.md         → .mdc가 참조 지시      → AI가 읽음
5. docs/query-mapping.md      → .mdc가 참조 지시      → AI가 읽음
```

AI는 이 5개의 문서를 조합하여 "L4는 DataBus를 통해 조회하고, audit_trail을 기록하고, 예외를 던지지 않는다"는 규칙을 이해하고 코드를 생성한다.

---

## 데이터 구조

### Sheet (운영 지식) — 운영팀이 관리하는 정적 데이터

| 데이터 | 파일 | 사용 Intent |
|--------|------|------------|
| 이벤트/프로모션 규칙 | `data/event_rules.json` | coupon |
| 교환/반품 정책 | `data/return_policy.json` | return |
| 상담 템플릿 | `data/templates.json` | 전체 |
| 장애/공지 | `data/incidents.json` | 전체 (우선 표시) |
| 상품 FAQ 가이드 | `data/faq_guides.json` | product (Phase 2) |

### Table (시스템 데이터) — MVP에서는 Mock JSON, Phase 2에서 실제 DB

| 데이터 | 사용 Intent |
|--------|------------|
| orders (주문) | shipping, return |
| order_items (주문 상품) | return |
| shipments (배송) | shipping |
| coupons / user_coupons (쿠폰) | coupon |

### Memory (기억 데이터)

| 데이터 | 용도 |
|--------|------|
| conversation_history | 개인 기억 — 과거 대화 세션 |
| conversation_messages | 개인 기억 — 과거 대화 상세 |
| response_examples | 집단 지식 — 상담원 우수 응답 |
| response_corrections | 집단 지식 — 봇 오답 기록 |

---

## API

| 엔드포인트 | 메서드 | 설명 | Phase |
|-----------|--------|------|-------|
| `/chat/query` | POST | 고객 질문 처리 (메인 파이프라인) | MVP |
| `/health` | GET | 서버 상태 확인 | MVP |
| `/context/user/{user_key}` | GET | 고객 정보 조회 | Phase 2 |
| `/context/order/{order_number}` | GET | 주문 정보 조회 | Phase 2 |
| `/admin/events` | CRUD | 이벤트 규칙 관리 | Phase 2 |
| `/admin/policies` | CRUD | 교환/반품 정책 관리 | Phase 2 |
| `/admin/templates` | CRUD | 상담 템플릿 관리 | Phase 2 |
| `/admin/incidents` | CRUD | 장애/공지 관리 | Phase 2 |
| `/admin/logs` | GET | 감사 로그 조회 | Phase 2 |

상세: `docs/api-spec.md` 참조

---

## 로컬 실행

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend(3000) → Backend(8000) 으로 연동된다.
환경 변수는 `frontend/.env.local.example`을 참고하여 `.env.local`을 생성한다.

---

## 마일스톤

| Phase | 범위 | 목표 |
|-------|------|------|
| **MVP** | 채팅 + 3개 Intent(배송/쿠폰/반품) + Mock 데이터 | 파이프라인 검증 |
| **Phase 1.5** | 기억 계층 + 말투 엔진 + 응답 검증(L8.5) | 응답 품질 향상 |
| **Phase 2** | 관리자 화면 + PostgreSQL + VectorStore(RAG) | 운영 가능 수준 |
| **Phase 3** | 네이버톡톡 연동 + MCP + Agent 모드 | 실서비스 |

### MVP 완료 기준

- [ ] "배송 언제 와요?" → 주문/배송 상태 응답
- [ ] "쿠폰 적용이 안 돼요" → 조건 분기 응답
- [ ] "반품하고 싶어요" → 정책 안내 응답
- [ ] 엔티티 부족 시 입력폼 요청
- [ ] 이관 조건 충족 시 상담사 연결 안내
- [ ] 프론트엔드 채팅 UI 동작

---

## 문서 체계

```
docs/
├── PRD.md                 ← 프로젝트 전체 정의 (최상위 기준)
├── prd/
│   ├── README.md          ← 기능별 PRD 작성 가이드 + 템플릿
│   └── 001-mvp-chat.md    ← MVP 채팅 파이프라인 PRD
├── data-dictionary.md     ← Sheet/Table/Memory/Tone 데이터 구조
├── layer-spec.md          ← 9개 레이어 상세 명세 + ChatbotState
├── query-mapping.md       ← Intent별 조회 순서 + 응답 분기
├── provider-spec.md       ← DataBus/Provider 인터페이스
├── module-registry.md     ← 전체 모듈 등록부
└── api-spec.md            ← REST API 엔드포인트
```

신규 기능 개발 시 `docs/prd/{번호}-{기능명}.md`에 상세 PRD를 작성한다.
작성 가이드: `docs/prd/README.md` 참조

---

## 개발자

**전용섭 (Jun Yong Sub)**
- Email: zerotoanother@gmail.com

---

## 라이선스

MIT
