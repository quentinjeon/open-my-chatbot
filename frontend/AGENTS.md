# Frontend 구조 안내

Next.js 14 (App Router) 기반 프론트엔드입니다.

## 폴더 구조

| 폴더 | 역할 |
|------|------|
| `app/chat/` | 고객 채팅 화면 |
| `app/admin/` | 운영자 관리 화면 (Phase 2) |
| `app/api/` | Next.js API Routes (백엔드 프록시) |
| `components/ui/` | 공통 UI 컴포넌트 (버튼, 인풋 등) |
| `components/layout/` | 레이아웃 컴포넌트 (헤더, 사이드바) |
| `lib/` | 유틸리티, API 클라이언트 |

## 화면별 구조

각 화면은 다음 패턴을 따릅니다:
```
app/{기능}/
├── page.tsx              ← 페이지 메인
├── components/           ← 해당 화면 전용 컴포넌트
│   ├── ComponentA.tsx
│   └── ComponentB.tsx
└── hooks/                ← 해당 화면 전용 훅
    └── useFeature.ts
```

## 참조 문서

| 작업 | 참조 |
|------|------|
| API 호출 | docs/api-spec.md |
| 채팅 UI | app/chat/AGENTS.md |
| 관리자 UI | app/admin/AGENTS.md |

## 실행 방법

```bash
npm install
npm run dev
```

Backend와 함께 실행: Frontend(3000) → Backend(8000)
