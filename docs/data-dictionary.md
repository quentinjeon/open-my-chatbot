# 데이터 사전 (Data Dictionary)

## 개요

챗봇 응답에 사용되는 모든 데이터를 Sheet(운영 지식) / Table(시스템 데이터) / Property Set(응답용 속성 묶음)으로 구분한다.

---

## Sheet 데이터 (운영팀 관리)

운영팀이 직접 관리하는 정적 지식. `backend/data/` 폴더에 JSON 파일로 저장.

### Sheet 1. 이벤트/프로모션 규칙

- **파일**: `backend/data/event_rules.json`
- **갱신 주기**: 이벤트 변경 시 (수기)
- **출처**: 마케팅팀 운영 시트, 스마트스토어 프로모션 설정
- **사용 Intent**: coupon

| Property | 타입 | 필수 | 설명 | 예시 |
|----------|------|------|------|------|
| event_id | string | Y | 이벤트 고유 ID | "EVT_2025_SPRING" |
| event_name | string | Y | 이벤트명 | "봄맞이 할인전" |
| start_at | datetime | Y | 시작일시 | "2025-03-01T00:00:00" |
| end_at | datetime | Y | 종료일시 | "2025-03-31T23:59:59" |
| coupon_type | string | N | 쿠폰 유형 | "percent" / "fixed" |
| discount_value | number | N | 할인값 | 10 (%) 또는 3000 (원) |
| min_purchase_amount | number | N | 최소 구매금액 | 30000 |
| max_discount_amount | number | N | 최대 할인금액 | 5000 |
| excluded_scope | string[] | N | 제외 카테고리/상품 | ["식품", "주류"] |
| stackable | boolean | N | 중복 적용 가능 여부 | false |
| customer_grade_condition | string | N | 등급 조건 | "VIP 이상" |
| notice_template | string | N | 안내 문구 템플릿 | "본 쿠폰은 {excluded}에는..." |

### Sheet 2. 교환/반품 정책

- **파일**: `backend/data/return_policy.json`
- **갱신 주기**: 정책 변경 시 (수기)
- **출처**: 운영정책 문서, 법무/운영팀 확정 문서
- **사용 Intent**: return

| Property | 타입 | 필수 | 설명 | 예시 |
|----------|------|------|------|------|
| policy_id | string | Y | 정책 ID | "RET_SIMPLE_CHANGE" |
| policy_type | string | Y | 정책 유형 | "교환" / "반품" / "환불" |
| reason_type | string | Y | 사유 유형 | "단순변심" / "불량" / "오배송" |
| eligible_days | number | Y | 신청 가능 기간 (일) | 7 |
| return_fee_payer | string | Y | 반품비 부담 | "고객" / "판매자" |
| return_fee_amount | number | N | 반품비 금액 | 3000 |
| evidence_required | boolean | N | 증빙 필요 여부 | true |
| refund_sla | string | N | 환불 소요 기간 | "반품 확인 후 3영업일" |
| compensation_rule | string | N | 보상 규칙 | "불량 시 교환+쿠폰 5000원" |
| escalation_required | boolean | N | 상담사 이관 필요 | false |
| template_message | string | Y | 안내 문구 | "단순변심 반품은 수령 후 7일..." |

### Sheet 3. 상담 템플릿

- **파일**: `backend/data/templates.json`
- **갱신 주기**: CS팀 문구 수정 시
- **출처**: CS팀 표준 문안, 브랜드 가이드
- **사용 Intent**: 전체

| Property | 타입 | 필수 | 설명 | 예시 |
|----------|------|------|------|------|
| template_id | string | Y | 템플릿 ID | "TMPL_SHIP_TRANSIT" |
| intent_type | string | Y | 대상 Intent | "shipping" |
| sub_intent | string | N | 세부 Intent | "in_transit" |
| tone | string | Y | 톤앤매너 | "polite" / "apologetic" |
| template_text | string | Y | 템플릿 본문 | "주문하신 상품은 {carrier}로..." |
| required_fields | string[] | Y | 필수 치환 필드 | ["carrier", "tracking_number"] |
| disclaimer | string | N | 필수 고지 문구 | "배송 상황에 따라 변동..." |

### Sheet 4. 장애/공지

- **파일**: `backend/data/incidents.json`
- **갱신 주기**: 장애 발생/복구 시 즉시
- **출처**: 운영팀 공지 입력, 개발팀 슬랙 공지
- **사용 Intent**: 전체 (장애 시 우선 표시)

| Property | 타입 | 필수 | 설명 | 예시 |
|----------|------|------|------|------|
| incident_id | string | Y | 장애 ID | "INC_20250224_001" |
| incident_type | string | Y | 장애 유형 | "결제" / "배송조회" / "로그인" |
| status | string | Y | 상태 | "발생" / "조치중" / "복구" |
| affected_scope | string | N | 영향 범위 | "네이버페이 결제" |
| start_at | datetime | Y | 발생 시각 | "2025-02-24T14:00:00" |
| resolved_at | datetime | N | 복구 시각 | null |
| customer_message | string | Y | 고객 안내 문구 | "현재 결제 시스템 점검 중..." |
| internal_note | string | N | 내부 메모 | "PG사 서버 장애" |

### Sheet 5. 상품 FAQ 가이드

- **파일**: `backend/data/faq_guides.json`
- **갱신 주기**: 상품/카테고리 변경 시
- **출처**: CS 자주 문의 정리본, 상품 상세페이지 FAQ
- **사용 Intent**: product (Phase 2)

| Property | 타입 | 필수 | 설명 | 예시 |
|----------|------|------|------|------|
| faq_id | string | Y | FAQ ID | "FAQ_FOOD_STORAGE" |
| product_id | string | N | 상품 ID (특정 상품용) | "PROD_001" |
| category | string | Y | FAQ 카테고리 | "보관방법" / "사용법" / "배송" |
| question_pattern | string | Y | 질문 패턴 | "냉동식품 보관은 어떻게..." |
| answer_template | string | Y | 답변 | "냉동식품은 수령 즉시 냉동..." |
| exception_note | string | N | 예외 사항 | "아이스크림류는 교환 불가" |

---

## Table 데이터 (시스템/실시간)

MVP에서는 Mock 데이터(JSON). Phase 2에서 실제 DB/API 연동.

### Table 1. orders (주문)

- **출처**: OMS / 쇼핑몰 주문 DB
- **갱신**: 실시간
- **사용 Intent**: shipping, return

| Property | 타입 | 설명 |
|----------|------|------|
| order_id | string | 주문 고유 ID |
| user_id | string | 고객 ID |
| order_number | string | 주문번호 (고객 노출용) |
| order_status | enum | 주문접수/결제완료/배송준비/배송중/배송완료/취소 |
| payment_status | enum | 대기/완료/실패/환불 |
| order_amount | number | 주문 금액 |
| discount_amount | number | 할인 금액 |
| shipping_fee | number | 배송비 |
| ordered_at | datetime | 주문 일시 |
| cancelable | boolean | 취소 가능 여부 |

### Table 2. order_items (주문 상품)

- **출처**: 주문 상세 DB
- **갱신**: 실시간
- **사용 Intent**: return

| Property | 타입 | 설명 |
|----------|------|------|
| order_item_id | string | 주문상품 ID |
| order_id | string | 주문 ID (FK) |
| product_id | string | 상품 ID |
| product_name | string | 상품명 |
| option_name | string | 옵션명 |
| quantity | number | 수량 |
| unit_price | number | 단가 |
| item_status | enum | 정상/교환요청/반품요청/교환완료/반품완료 |
| delivered_at | datetime | 수령 일시 |

### Table 3. shipments (배송)

- **출처**: 택배사 연동 API, OMS 배송 테이블
- **갱신**: 실시간
- **사용 Intent**: shipping

| Property | 타입 | 설명 |
|----------|------|------|
| shipment_id | string | 배송 ID |
| order_id | string | 주문 ID (FK) |
| carrier_code | string | 택배사 코드 |
| carrier_name | string | 택배사명 |
| tracking_number | string | 송장번호 |
| shipment_status | enum | 준비중/집하/배송중/배달중/배송완료 |
| dispatched_at | datetime | 발송 일시 |
| estimated_delivery_date | date | 예상 도착일 |
| delivered_at | datetime | 배송 완료 일시 |
| delay_flag | boolean | 지연 여부 |
| delay_reason | string | 지연 사유 |

### Table 4. coupons / user_coupons (쿠폰)

- **출처**: 프로모션 엔진 DB, 쇼핑몰 쿠폰 API
- **갱신**: 실시간
- **사용 Intent**: coupon

| Property | 타입 | 설명 |
|----------|------|------|
| coupon_id | string | 쿠폰 ID |
| coupon_name | string | 쿠폰명 |
| discount_type | enum | percent/fixed |
| discount_value | number | 할인값 |
| min_order_amount | number | 최소 주문 금액 |
| max_discount_amount | number | 최대 할인 금액 |
| valid_from | datetime | 유효 시작 |
| valid_to | datetime | 유효 종료 |
| applicable_scope | string | 적용 범위 |
| excluded_scope | string | 제외 범위 |
| user_coupon_status | enum | 다운로드/사용완료/만료 |

---

## Memory 데이터 (기억 계층)

대화 이력과 학습 데이터. `backend/memory/` 모듈에서 관리.

### Memory 1. conversation_history (대화 세션)

- **저장소**: RDB (Phase 2), JSON (MVP)
- **갱신**: 대화 종료 시 자동 저장
- **용도**: 개인 기억 — 같은 고객의 과거 대화 조회

| Property | 타입 | 필수 | 설명 |
|----------|------|------|------|
| conversation_id | string | Y | 대화 세션 ID |
| user_key | string | Y | 고객 식별키 (인덱스) |
| channel | string | Y | 채널 |
| intent | string | N | 주요 의도 |
| started_at | datetime | Y | 시작 시각 |
| ended_at | datetime | N | 종료 시각 |
| resolution | enum | N | 해결됨/미해결/이관됨 |
| handled_by | enum | Y | bot/agent/bot_to_agent |
| summary | string | N | 대화 요약 (LLM 생성) |
| message_count | number | N | 메시지 수 |

### Memory 2. conversation_messages (개별 메시지)

- **저장소**: RDB (Phase 2), JSON (MVP)
- **갱신**: 메시지마다 실시간 저장
- **용도**: 개인 기억 — 과거 대화의 상세 내용

| Property | 타입 | 필수 | 설명 |
|----------|------|------|------|
| message_id | string | Y | 메시지 ID |
| conversation_id | string | Y | 대화 세션 ID (FK) |
| sender_type | enum | Y | user/bot/agent |
| message_text | string | Y | 메시지 내용 |
| intent | string | N | 분류된 의도 |
| entities_snapshot | dict | N | 추출된 엔티티 |
| created_at | datetime | Y | 생성 시각 |
| audit_snapshot | dict | N | 감사 로그 스냅샷 |

### Memory 3. response_examples (상담원 응답 사례)

- **저장소**: VectorStore (Phase 2), JSON (MVP)
- **갱신**: 상담원 대화 종료 후 수집
- **용도**: 집단 지식 — 우수 응답 패턴 학습

| Property | 타입 | 필수 | 설명 |
|----------|------|------|------|
| example_id | string | Y | 사례 ID |
| intent | string | Y | 의도 (인덱스) |
| question_pattern | string | Y | 고객 질문 (익명화) |
| agent_response | string | Y | 상담원 답변 |
| customer_reaction | enum | N | positive/negative/none |
| quality_score | number | N | QA 평가 점수 (1~5) |
| source_conversation | string | N | 원본 대화 ID |
| used_count | number | N | 봇이 참고한 횟수 |
| created_at | datetime | Y | 생성 시각 |

### Memory 4. response_corrections (봇 오답 기록)

- **저장소**: RDB (Phase 2), JSON (MVP)
- **갱신**: 상담원이 봇 응답을 수정할 때 자동 기록
- **용도**: 집단 지식 — 같은 실수 반복 방지

| Property | 타입 | 필수 | 설명 |
|----------|------|------|------|
| correction_id | string | Y | 수정 ID |
| intent | string | Y | 의도 |
| question_pattern | string | Y | 어떤 질문에 |
| bot_response | string | Y | 봇이 이렇게 답했는데 |
| agent_correction | string | Y | 상담원이 이렇게 고쳤다 |
| error_type | enum | Y | 사실오류/톤부적절/정책위반/정보누락 |
| source_conversation | string | N | 원본 대화 ID |
| created_at | datetime | Y | 생성 시각 |

---

## Tone 데이터 (말투 규칙)

말투 엔진이 사용하는 규칙. `backend/tone/` 모듈에서 관리.

### Tone 1. tone_rules (톤 결정 규칙)

- **파일**: `backend/tone/tone_rules.json`
- **갱신**: CS팀 검토 후 수정
- **용도**: 상황별 톤 결정, 금지/필수 표현 관리

| Property | 타입 | 필수 | 설명 |
|----------|------|------|------|
| tone_type | enum | Y | informative/polite/warm/empathetic/apologetic/deep_apology/concise |
| conditions | dict | Y | 적용 조건 (감정, 반복, 턴수 등) |
| forbidden_phrases | string[] | N | 금지 표현 |
| required_phrases | string[] | N | 필수 표현 |
| sentence_structure | string | N | 문장 구조 규칙 |
| example | string | N | 예시 문구 |

---

## Property Set (Intent별 최소 속성 묶음)

챗봇이 응답 생성에 사용하는 최소 데이터셋.

### Property Set A. 배송문의 응답용

| Property | 출처 |
|----------|------|
| order_number | Table: orders |
| order_status | Table: orders |
| shipment_status | Table: shipments |
| carrier_name | Table: shipments |
| tracking_number | Table: shipments |
| estimated_delivery_date | Table: shipments |
| delay_flag | Table: shipments |
| delay_reason | Table: shipments |

### Property Set B. 쿠폰문의 응답용

| Property | 출처 |
|----------|------|
| event_name | Sheet: event_rules |
| event_active | Sheet: event_rules (start_at/end_at 계산) |
| coupon_name | Table: coupons |
| coupon_validity | Table: coupons (valid_to 계산) |
| min_order_amount | Sheet: event_rules 또는 Table: coupons |
| excluded_scope | Sheet: event_rules 또는 Table: coupons |
| stackable | Sheet: event_rules |
| user_coupon_status | Table: user_coupons |

### Property Set C. 교환/반품문의 응답용

| Property | 출처 |
|----------|------|
| order_item_status | Table: order_items |
| delivered_at | Table: order_items |
| reason_type | L3에서 추출 |
| eligible_days | Sheet: return_policy |
| return_fee_payer | Sheet: return_policy |
| return_fee_amount | Sheet: return_policy |
| refund_sla | Sheet: return_policy |
| template_message | Sheet: return_policy |
