# 챗봇 처리 레이어 명세 (Layer Specification)

## 개요

모든 상담 요청은 9개 레이어를 순차적으로 통과한다.
LangGraph의 StateGraph로 구현하며, 각 레이어는 독립된 노드(함수)다.

## 흐름도

```
L1 질문수신 → L2 의도분류 → L3 엔티티추출
                                  │
                          ┌───────┴────────┐
                      엔티티 충분        엔티티 부족
                          │                 │
                     L4 데이터검색      입력폼 요청 → L9
                     (DataBus/Provider)
                          │
                     L5 문맥결합
                     (개인기억 조회)
                          │
                     L6 정책/권한
                          │
                   ┌──────┼──────┐
               응답가능  본인확인  응답불가
                   │      │       │
                   │  확인흐름     │
                   │      │       │
                   └──────┼───────┘
                          │
                     L7 이관판단
                          │
                   ┌──────┴──────┐
               봇 응답      상담사 이관
                   │            │
                   └──────┬─────┘
                          │
                     L8 응답구성
                     (ToneEngine + 집단지식)
                          │
                    L8.5 응답검증
                     (금지표현/오답패턴)
                          │
                     L9 클로징UI
                     (기억 저장)
```

## State 구조 (ChatbotState)

모든 레이어가 읽고 쓰는 공유 상태 객체.
파일: `backend/models/state.py`

| 필드 | 타입 | 생성 레이어 | 설명 |
|------|------|------------|------|
| raw_text | str | L1 | 원본 질문 텍스트 |
| channel | str | L1 | 채널 ("naver_talktalk" / "web") |
| user_key | str | L1 | 채널별 사용자 식별키 |
| input_type | str | L1 | "text" / "button_click" / "form_submit" |
| timestamp | str | L1 | 입력 시각 (ISO) |
| intent | str \| None | L2 | 분류된 의도 |
| intent_confidence | float | L2 | 의도 신뢰도 (0~1) |
| sub_intent | str \| None | L2 | 세부 의도 |
| entities | dict | L3 | 추출된 엔티티 |
| needs_identity_verification | bool | L3 | 본인확인 필요 여부 (초기 추정) |
| emotion_signal | str \| None | L3 | 감정 신호 |
| facts | dict | L4 | 조회된 근거 데이터 |
| missing_fields | list[str] | L4 | 조회 실패/부족 필드 |
| data_freshness | dict | L4 | 데이터 신선도 |
| source_trace | list[dict] | L4 | 출처 추적 로그 |
| active_incident | dict \| None | L4 | 현재 장애 정보 |
| messages | list | L5 | 전체 대화 이력 |
| context_summary | str \| None | L5 | 이전 대화 요약 |
| customer_sentiment | str | L5 | 고객 감정 상태 |
| repeat_issue_flag | bool | L5 | 반복 문의 여부 |
| promised_action_flag | bool | L5 | 이전 약속 미이행 여부 |
| bot_can_answer | bool | L6 | 봇 응답 가능 여부 |
| requires_verification | bool | L6 | 본인확인 필요 (최종) |
| restricted_response | bool | L6 | 응답 제한 (장애 등) |
| policy_note | str \| None | L6 | 정책 메모 |
| handoff_decision | bool | L7 | 상담사 이관 여부 |
| handoff_reason | str \| None | L7 | 이관 사유 |
| handoff_priority | str | L7 | 이관 우선순위 |
| handoff_payload | dict \| None | L7 | 상담사 전달 패키지 |
| bubble_text | str \| None | L8 | 말풍선 텍스트 |
| buttons | list[dict] | L8 | 빠른선택 버튼 목록 |
| form_schema | dict \| None | L8 | 입력폼 스키마 |
| tone_type | str | L8 | 톤앤매너 |
| template_id | str \| None | L8 | 사용된 템플릿 ID |
| final_response | dict \| None | L9 | 채널별 최종 렌더링 |
| audit_trail | list[dict] | 전체 | 감사 로그 |

---

## L1. 질문 수신 레이어

- **파일**: `backend/layers/l1_receive.py`
- **함수**: `l1_receive(state: ChatbotState) -> dict`
- **입력**: 채널에서 들어온 raw 메시지
- **출력**: raw_text, channel, user_key, input_type, timestamp

### 로직
1. 입력 타입 판별 (텍스트 / 버튼클릭 / 폼입력)
2. user_key로 사용자 식별
3. 타임스탬프 기록

### 분기
- 없음. 항상 L2로 진행.

---

## L2. 의도분류 레이어

- **파일**: `backend/layers/l2_classify.py`
- **함수**: `l2_classify(state: ChatbotState) -> dict`
- **입력**: raw_text, messages (이전 대화)
- **출력**: intent, intent_confidence, sub_intent

### 지원 Intent

| Intent | 설명 | Sub-intent 예시 |
|--------|------|-----------------|
| shipping | 배송 문의 | tracking, delay, not_received |
| coupon | 쿠폰/할인 문의 | not_applied, expired, condition |
| return | 교환/반품 문의 | exchange, refund, defect |
| product | 상품 문의 (Phase 2) | usage, storage, option |
| login | 로그인 문의 (Phase 2) | locked, password, provider |
| complaint | 불만/클레임 | — |
| human_request | 상담원 연결 요청 | — |
| other | 기타 | — |

### 로직
1. LLM(GPT-4o)에 분류 프롬프트 전송
2. 이전 대화 문맥 포함 (multi-turn)
3. confidence 0~1 반환

### 분기
- 없음. 항상 L3로 진행.
- 단, confidence < 0.5이면 L7에서 이관 점수 +40

---

## L3. 엔티티 추출 / 식별 레이어

- **파일**: `backend/layers/l3_extract.py`
- **함수**: `l3_extract(state: ChatbotState) -> dict`
- **입력**: raw_text, intent
- **출력**: entities, needs_identity_verification, emotion_signal

### Intent별 필요 엔티티

| Intent | 필수 엔티티 | 선택 엔티티 |
|--------|------------|------------|
| shipping | order_number | — |
| coupon | — | coupon_name, product_name |
| return | order_number | reason_type, product_name |

### 로직
1. LLM 또는 정규식으로 엔티티 추출
2. 감정 신호 탐지 (angry/frustrated/neutral)
3. 본인확인 필요 여부 초기 판단

### 분기 (조건부)
- **엔티티 충분**: → L4 데이터 검색
- **엔티티 부족**: → 입력폼 요청 → L9 클로징 (다음 입력 대기)

---

## L4. 데이터 검색 레이어

- **파일**: `backend/layers/l4_fetch.py`
- **함수**: `l4_fetch(state: ChatbotState) -> dict`
- **입력**: intent, entities, user_key
- **출력**: facts, missing_fields, data_freshness, source_trace, active_incident
- **의존 모듈**: `backend/databus/` (DataBus), `backend/providers/` (Provider)

### DataBus 흐름

L4는 데이터 출처를 직접 알지 못한다.
DataBus에 "intent + entities" 기반 요청을 보내면, DataBus가 등록된 Provider를 호출.

```
L4 → DataBus.query(intent, entities)
       ├→ JSONProvider (MVP)
       ├→ RDBProvider (Phase 2)
       ├→ VectorStoreProvider (Phase 2)
       ├→ MCPProvider (Phase 3)
       └→ ExternalAPIProvider (Phase 3)
```

→ 상세: [docs/provider-spec.md](./provider-spec.md) 참조

### 조회 매핑

→ 상세: [docs/query-mapping.md](./query-mapping.md) 참조

| Intent | Sheet 조회 | Table 조회 |
|--------|-----------|-----------|
| shipping | incidents | orders, shipments |
| coupon | event_rules, incidents | coupons, user_coupons |
| return | return_policy, incidents | orders, order_items |

### 로직
1. **항상** 장애/공지 확인 (incidents)
2. Intent별 매핑에 따라 Sheet + Table 조회
3. 부족한 필드 기록 (missing_fields)
4. 출처 추적 기록 (source_trace)

### 분기
- 없음. 항상 L5로 진행.

---

## L5. 대화 문맥 결합 레이어

- **파일**: `backend/layers/l5_context.py`
- **함수**: `l5_context(state: ChatbotState) -> dict`
- **입력**: user_key, intent, facts, emotion_signal, messages
- **출력**: context_summary, customer_sentiment, repeat_issue_flag, promised_action_flag, personal_context, customer_profile
- **의존 모듈**: `backend/memory/` (MemoryStore)

### 로직
1. **개인 기억 조회** (MemoryStore): 같은 user_key의 과거 대화 세션 + 메시지 조회
2. 현재 세션 대화 이력 조회 (최대 10턴)
3. 반복 문의 감지 (같은 intent 2회 이상, 과거 대화 포함)
4. 이전 상담원 약속 감지
5. 감정 상태 종합 (현재 감정 + 이력 기반)
6. **customer_profile** 생성: 과거 대화 빈도, 주요 문의 유형, 해결률 요약

### 감정 상태 값

| 값 | 설명 |
|----|------|
| positive | 긍정적 |
| neutral | 보통 |
| negative | 불만 |
| escalated | 강한 불만 / 분노 |

### 분기
- 없음. 항상 L6로 진행.

---

## L6. 정책 / 권한 판단 레이어

- **파일**: `backend/layers/l6_policy.py`
- **함수**: `l6_policy(state: ChatbotState) -> dict`
- **입력**: intent, facts, needs_identity_verification, active_incident, missing_fields, intent_confidence
- **출력**: bot_can_answer, requires_verification, restricted_response, policy_note

### 판단 규칙

| 조건 | 결과 |
|------|------|
| 본인확인 필요 + 미인증 | requires_verification = true |
| 장애 진행 중 | restricted_response = true |
| missing_fields >= 1 | bot_can_answer = false |
| intent_confidence < 0.7 | bot_can_answer = false |

### 분기 (조건부)
- **requires_verification = true**: → 본인확인 흐름 (interrupt)
- **그 외**: → L7 이관 판단

---

## L7. 상담원 이관 판단 레이어 (에스컬레이션 엔진)

- **파일**: `backend/layers/l7_escalation.py`
- **함수**: `l7_escalation(state: ChatbotState) -> dict`
- **입력**: ChatbotState 전체
- **출력**: handoff_decision, handoff_reason, handoff_priority, handoff_payload

### 점수 기반 판단

| 조건 | 점수 |
|------|------|
| intent_confidence < 0.5 | +40 |
| missing_fields >= 2 | +30 |
| customer_sentiment == "escalated" | +50 |
| repeat_issue_flag == true | +30 |
| promised_action_flag == true | +20 |
| restricted_response == true | +40 |
| intent가 complaint 또는 legal | +60 |
| 고객이 "상담원/사람/담당자" 키워드 사용 | +100 |

- **50점 이상**: 이관 (handoff_decision = true)
- **80점 이상**: 긴급 이관 (priority = "urgent")

### handoff_payload 구조

상담사에게 전달되는 요약 패키지:

```json
{
  "customer_question": "원본 질문",
  "intent": "분류된 의도",
  "entities": {"추출된 엔티티"},
  "fetched_data_summary": "조회된 데이터 요약",
  "already_told_customer": "이미 안내한 내용",
  "sentiment": "고객 감정",
  "recommended_action": "추천 액션",
  "escalation_reasons": ["이관 사유들"]
}
```

### 분기
- 없음. 항상 L8로 진행. (handoff 여부는 L8에서 분기)

---

## L8. 응답 구성 레이어

- **파일**: `backend/layers/l8_compose.py`
- **함수**: `l8_compose(state: ChatbotState) -> dict`
- **입력**: handoff_decision, intent, facts, customer_sentiment, active_incident, personal_context, customer_profile
- **출력**: bubble_text, buttons, form_schema, tone_type, template_id
- **의존 모듈**: `backend/tone/` (ToneEngine), `backend/memory/` (집단 지식)

### 로직
1. **이관인 경우**: 이관 안내 문구 + 대기 버튼
2. **봇 응답인 경우**:
   - **ToneEngine으로 톤 결정** (감정 + 반복 + 턴수 + 이력 종합)
   - **집단 지식 참조**: 유사 질문의 우수 상담원 응답 사례 검색
   - **오답 패턴 체크**: response_corrections에서 같은 유형의 실수 있는지 확인
   - 템플릿 조회 (intent + sub_intent + tone)
   - 템플릿에 facts 데이터 치환
   - 집단 지식으로 답변 보완/조정
   - 장애 공지 있으면 앞에 추가
   - 후속 버튼 생성
   - 부족한 정보 있으면 입력폼 추가

### 톤 결정 (ToneEngine 위임)

| 톤 타입 | 조건 |
|---------|------|
| informative | 단순 정보 요청, 긍정 감정, 첫 문의 |
| polite | 기본 톤, 중립 감정 |
| warm | 단골 고객, 긍정 이력 |
| empathetic | 부정 감정, 2회차 문의 |
| apologetic | 명확한 불만, 서비스 문제 |
| deep_apology | 강한 불만 + 반복 + 미해결 이력 |
| concise | 빠른 답변 요청, "간단히" 키워드 |

→ 상세: `backend/tone/tone_rules.json` 참조

### 분기
- 없음. 항상 L8.5로 진행.

---

## L8.5 응답 검증 레이어

- **파일**: `backend/layers/l8_5_validate.py`
- **함수**: `l8_5_validate(state: ChatbotState) -> dict`
- **입력**: bubble_text, tone_type, facts, intent
- **출력**: validation_passed, validation_issues, revised_text

### 검증 항목

| 항목 | 설명 |
|------|------|
| 금지 표현 | tone_rules의 forbidden_phrases 매칭 |
| 사실 정합성 | bubble_text의 숫자/날짜가 facts와 일치하는지 |
| 오답 패턴 | response_corrections에 유사 패턴 있는지 |
| 톤 일관성 | 설정된 tone_type과 실제 문체 일치 여부 |
| 정보 누락 | 필수 Property가 답변에 포함되었는지 |

### 로직
1. 규칙 기반 검증 (정규식, 키워드 매칭)
2. 검증 실패 시 `validation_issues` 기록
3. 경미한 문제는 자동 수정 (`revised_text`)
4. 심각한 문제는 L8 재실행 (최대 1회)

### 분기
- **validation_passed = true**: → L9
- **validation_passed = false + 자동 수정 가능**: → 수정 후 L9
- **validation_passed = false + 자동 수정 불가**: → L8 재실행 (1회 한정)

---

## L9. 클로징 UI 레이어

- **파일**: `backend/layers/l9_closing.py`
- **함수**: `l9_closing(state: ChatbotState) -> dict`
- **입력**: bubble_text, buttons, form_schema, channel
- **출력**: final_response

### 로직
1. 채널별 렌더링 포맷 변환
   - naver_talktalk: 네이버톡톡 메시지 API 포맷
   - web: 자체 웹 채팅 위젯 포맷

### UI 요소

| 요소 | 설명 | 예시 |
|------|------|------|
| 말풍선 | 텍스트 응답 | "주문하신 상품은..." |
| 빠른선택 버튼 | 후속 액션 | ["배송조회", "다른문의", "상담원연결"] |
| 입력폼 | 추가 정보 입력 | 주문번호, 휴대폰 뒤 4자리 |

### 후처리
1. **감사 로그 저장**: 사용한 facts, 템플릿, 톤, 출처를 기록
2. **기억 저장**: 현재 대화를 conversation_history + conversation_messages에 저장
3. **피드백 대기**: 상담원 수정이 발생하면 response_corrections에 기록

### 분기
- 없음. 감사 로그 저장 후 종료.
