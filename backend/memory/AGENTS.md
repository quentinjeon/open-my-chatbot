# backend/memory/ — 기억 계층

## 역할
챗봇의 기억을 관리한다. 두 가지 축이 있다.

### 1. 개인 기억 (Personal Memory)
- 같은 고객(user_key)의 과거 대화 세션과 메시지를 저장/조회
- L5(문맥결합 레이어)에서 사용
- "지난번에 물어봤던 것" 맥락을 유지

### 2. 집단 지식 (Collective Knowledge)
- 상담원 우수 응답 사례 (response_examples)
- 봇 오답 기록 (response_corrections)
- L8(응답구성 레이어)에서 사용
- 좋은 답변은 학습, 나쁜 답변은 반복 방지

## 파일 구조
| 파일 | 역할 |
|------|------|
| `store.py` | `MemoryStore` 인터페이스 정의 |
| `json_memory.py` | JSON 파일 기반 구현 (MVP) |
| `rdb_memory.py` | PostgreSQL 기반 구현 (Phase 2, 미구현) |
| `collector.py` | 상담원 응답 수집기 (Phase 1.5, 미구현) |
| `correction_tracker.py` | 봇 오답 기록기 (Phase 1.5, 미구현) |

## 핵심 규칙
1. 모든 접근은 `MemoryStore` 인터페이스를 통해
2. 개인 정보는 익명화 후 저장 (이름, 전화번호 마스킹)
3. 저장소 교체 시 `json_memory.py` → `rdb_memory.py`로 스왑 (Layer 코드 변경 없음)

## 참조 문서
- `docs/data-dictionary.md` — Memory 데이터 스키마
- `docs/layer-spec.md` — L5, L8 레이어에서의 사용법
- `docs/module-registry.md` — 모듈 등록부
