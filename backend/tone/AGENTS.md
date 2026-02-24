# backend/tone/ — 말투 엔진

## 역할
고객 상황에 맞는 말투(톤)를 결정하고, 금지/필수 표현을 관리한다.

## 톤 타입 (7가지)
| 톤 | 사용 조건 |
|----|----------|
| informative | 단순 정보 요청, 긍정 감정, 첫 문의 |
| polite | 기본 톤, 중립 감정 |
| warm | 단골 고객, 긍정 이력 |
| empathetic | 부정 감정, 2회차 문의 |
| apologetic | 명확한 불만, 서비스 문제 |
| deep_apology | 강한 불만 + 반복 + 미해결 |
| concise | "간단히", "짧게" 등 키워드 |

## 파일 구조
| 파일 | 역할 |
|------|------|
| `engine.py` | `ToneEngine` — 톤 결정 엔진 |
| `tone_rules.json` | 톤별 조건, 금지/필수 표현, 문장 구조, 예시 |
| `phrase_checker.py` | `PhraseChecker` — 금지/필수 표현 검증 |

## 사용 위치
- **L8 응답구성**: `ToneEngine.decide_tone()`으로 톤 결정
- **L8.5 응답검증**: `PhraseChecker.check()`로 금지 표현 검증

## 핵심 규칙
1. 톤 규칙 변경은 `tone_rules.json`만 수정 (코드 변경 불필요)
2. CS팀 검토 후 금지/필수 표현 추가
3. 새 톤 타입 추가 시 `engine.py`의 `decide_tone()` 로직도 업데이트

## 참조 문서
- `docs/data-dictionary.md` — Tone 데이터 스키마
- `docs/layer-spec.md` — L8, L8.5 레이어 명세
