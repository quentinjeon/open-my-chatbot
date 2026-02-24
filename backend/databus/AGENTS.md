# backend/databus/ — DataBus (Provider 라우터)

## 역할
Layer(특히 L4)가 직접 데이터 출처를 알지 않아도 되도록 추상화하는 라우팅 계층.

## 파일 구조
| 파일 | 역할 |
|------|------|
| `base.py` | `BaseProvider`, `ProviderResult` 인터페이스 정의 |
| `router.py` | `DataBus` 라우팅 엔진 — 등록된 Provider 중 적합한 것 호출 |
| `registry.py` | Provider 등록/초기화 — 앱 시작 시 호출 |

## 핵심 규칙
1. 새 Provider 추가 시 `registry.py`에만 등록하면 됨 (Layer 코드 수정 불필요)
2. `BaseProvider`를 상속해야 DataBus에 등록 가능
3. priority 값이 높을수록 우선 사용 (같은 data_type을 여러 Provider가 지원할 때)

## 참조 문서
- `docs/provider-spec.md` — Provider 인터페이스 명세
- `docs/module-registry.md` — 모듈 등록부
