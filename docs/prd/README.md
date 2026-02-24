# 기능별 PRD 작성 가이드

## 규칙

- 파일명: `{3자리번호}-{기능명-kebab-case}.md`
- 예시: `001-mvp-chat.md`, `002-memory-layer.md`, `003-tone-engine.md`
- PRD.md(메인)에 Phase/마일스톤 연결 필수

## 템플릿

```markdown
# PRD-{번호}: {기능명}

## Phase
어떤 Phase에 해당하는지

## 목적
이 기능이 왜 필요한지 (1~2문장)

## 범위
### 포함
- 이번에 만들 것

### 미포함
- 이번에 안 만들 것

## 연관 레이어
| 레이어 | 변경 사항 |
|--------|----------|
| L4 데이터검색 | 예: VectorStore Provider 추가 |

## 연관 Provider / 모듈
| 모듈 | 변경 사항 |
|------|----------|
| backend/memory/ | 예: MemoryStore 초기 구현 |

## 데이터 변경
data-dictionary.md 기준 추가/변경되는 데이터

## API 변경
api-spec.md 기준 추가/변경되는 엔드포인트

## 완료 기준
- [ ] 체크리스트 항목
```

## 현재 등록된 PRD

| 번호 | 기능 | Phase | 상태 |
|------|------|-------|------|
| 001 | MVP 채팅 파이프라인 | MVP | 진행중 |
