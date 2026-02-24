# 관리자 화면 안내

운영팀이 정책/이벤트/템플릿을 관리하는 화면입니다. (Phase 2)

## 하위 페이지

| 경로 | 기능 | 데이터 |
|------|------|--------|
| /admin | 대시보드 (개요) | — |
| /admin/events | 이벤트 규칙 관리 | event_rules.json |
| /admin/policies | 반품/교환 정책 관리 | return_policy.json |
| /admin/templates | 상담 템플릿 관리 | templates.json |
| /admin/incidents | 장애/공지 관리 | incidents.json |
| /admin/logs | 상담 로그 조회 | audit_trail |

## UI 패턴

- 좌측 사이드바 네비게이션 (layout.tsx에서 정의)
- 테이블 목록 → 행 클릭 → 편집 모달/페이지
- CRUD: 목록 조회 + 추가 + 수정 + 삭제

## API 연동

- 관리자 API: `GET/POST/PUT/DELETE /admin/{resource}`
- 상세: docs/api-spec.md - 관리자 API 섹션
