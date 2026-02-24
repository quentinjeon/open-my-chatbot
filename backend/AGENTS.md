# Backend 구조 안내

이 폴더는 Python FastAPI + LangGraph 기반 챗봇 백엔드입니다.

## 폴더 구조

| 폴더/파일 | 역할 |
|----------|------|
| `main.py` | FastAPI 서버 진입점. uvicorn으로 실행. |
| `api/` | API 라우터. FastAPI APIRouter 사용. |
| `layers/` | 파이프라인 레이어 노드 (L1~L9 + L8.5). 핵심 비즈니스 로직. |
| `providers/` | DataBus Provider 구현체. 데이터 출처 추상화. |
| `databus/` | Provider 라우팅 엔진. L4와 Provider 사이의 중개자. |
| `memory/` | 기억 계층. 개인 기억 + 집단 지식 관리. |
| `tone/` | 말투 엔진. 톤 결정 + 금지/필수 표현 관리. |
| `tools/` | 레거시 데이터 조회 서비스 (providers로 이관 중). |
| `data/` | 운영팀 관리 정적 데이터 (JSON 파일). |
| `models/` | Pydantic 모델. ChatbotState 등 데이터 구조 정의. |

## 모듈 의존 관계

```
api/ → layers/graph.py → layers/l1~l9
                              │
                   L4 → databus/ → providers/
                   L5 → memory/ (개인 기억)
                   L8 → memory/ (집단 지식) + tone/ (톤 결정)
                   L8.5 → tone/ (표현 검증)
```

## 작업 시 참조 문서

| 작업 | 참조 문서 |
|------|----------|
| 전체 맥락 파악 | `docs/PRD.md` |
| 레이어 로직 수정 | `docs/layer-spec.md` |
| 데이터 조회 수정 | `docs/query-mapping.md`, `docs/data-dictionary.md` |
| Provider 추가/교체 | `docs/provider-spec.md` |
| 모듈 등록/확인 | `docs/module-registry.md` |
| API 추가/변경 | `docs/api-spec.md` |

## 실행 방법

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## 의존성

- Python 3.12+
- FastAPI, uvicorn
- LangGraph, LangChain
- OpenAI
- Pydantic v2
