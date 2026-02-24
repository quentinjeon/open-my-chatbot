# 질문 유형별 데이터 조회 매핑표 (Query Mapping)

## 개요

고객 질문의 Intent에 따라 어떤 데이터(Sheet/Table)를 조회하고, 어떤 Property로 응답하는지 정의한다.
L4(데이터 검색)와 L8(응답 구성)이 이 문서를 기준으로 동작한다.

---

## 공통 규칙

1. **모든 Intent에서 장애/공지(incidents) 먼저 확인**
2. 장애 진행 중이면 관련 안내 문구를 응답 앞에 추가
3. 데이터 조회 실패 시 missing_fields에 기록, 예외를 던지지 않음

---

## Intent: shipping (배송 문의)

### 필요 엔티티

| 엔티티 | 필수 | 추출 방법 |
|--------|------|----------|
| order_number | Y | 정규식 + LLM |

### 조회 순서

| 순서 | 유형 | 데이터 | 조회 조건 | 필요 Property |
|------|------|--------|----------|---------------|
| 1 | Sheet | incidents | status != "복구" | incident_type, customer_message |
| 2 | Table | orders | order_number 일치 | order_id, order_status, ordered_at |
| 3 | Table | shipments | order_id 일치 | carrier_name, tracking_number, shipment_status, estimated_delivery_date, delay_flag, delay_reason |

### 응답 분기

| 조건 | 응답 방식 | 템플릿 ID |
|------|----------|-----------|
| order_number 없음 | 주문번호 입력 요청 (폼) | — |
| 장애 진행 중 | 장애 안내 + 현재 상태 | TMPL_INCIDENT |
| order_status = "주문접수" / "결제완료" | "상품 준비 중, N일 내 발송 예정" | TMPL_SHIP_PREPARING |
| shipment_status = "배송중" | 송장번호 + 예상 도착일 | TMPL_SHIP_TRANSIT |
| shipment_status = "배송완료" | 수령 확인 + 후속 버튼 | TMPL_SHIP_DELIVERED |
| delay_flag = true | 지연 사유 + 사과 + 상담원 버튼 | TMPL_SHIP_DELAYED |

### 후속 버튼

| 상태 | 버튼 |
|------|------|
| 배송중 | [배송 실시간 추적] [다른 문의] |
| 배송완료 | [교환/반품 신청] [다른 문의] |
| 지연 | [상담원 연결] [다른 문의] |

---

## Intent: coupon (쿠폰/할인 문의)

### 필요 엔티티

| 엔티티 | 필수 | 추출 방법 |
|--------|------|----------|
| coupon_name | N | LLM |
| product_name | N | LLM |

### 조회 순서

| 순서 | 유형 | 데이터 | 조회 조건 | 필요 Property |
|------|------|--------|----------|---------------|
| 1 | Sheet | incidents | status != "복구" | incident_type, customer_message |
| 2 | Sheet | event_rules | 현재 시각이 start_at~end_at 범위 | event_name, min_purchase_amount, excluded_scope, stackable |
| 3 | Table | user_coupons | user_key 일치 | coupon_name, discount_type, discount_value, valid_to, user_coupon_status, min_order_amount, excluded_scope |

### 응답 분기

| 조건 | 응답 방식 | 템플릿 ID |
|------|----------|-----------|
| 쿠폰 적용 안 됨 문의 | 조건 불충족 분석 → 사유 설명 | TMPL_COUPON_NOT_APPLIED |
| 유효 이벤트 문의 | 현재 이벤트 목록 + 조건 안내 | TMPL_COUPON_EVENTS |
| 쿠폰 만료 | 만료 안내 + 대체 이벤트 | TMPL_COUPON_EXPIRED |
| 중복 적용 문의 | stackable 여부 안내 | TMPL_COUPON_STACK |

### 쿠폰 미적용 사유 분석 (L8에서 처리)

| 체크 항목 | 조건 | 안내 예시 |
|----------|------|----------|
| 최소 금액 | 주문금액 < min_order_amount | "3만원 이상 구매 시 적용 가능합니다" |
| 제외 상품 | 상품이 excluded_scope에 포함 | "해당 카테고리는 쿠폰 적용이 제외됩니다" |
| 만료 | 현재 > valid_to | "해당 쿠폰은 N월 N일에 만료되었습니다" |
| 사용완료 | user_coupon_status = "사용완료" | "이미 사용된 쿠폰입니다" |
| 등급 | 고객 등급 미충족 | "VIP 등급 이상 사용 가능한 쿠폰입니다" |

### 후속 버튼

| 상태 | 버튼 |
|------|------|
| 기본 | [내 쿠폰 목록] [진행중 이벤트] [다른 문의] |
| 미적용 | [적용 가능 쿠폰 보기] [상담원 연결] |

---

## Intent: return (교환/반품 문의)

### 필요 엔티티

| 엔티티 | 필수 | 추출 방법 |
|--------|------|----------|
| order_number | Y | 정규식 + LLM |
| reason_type | N | LLM (단순변심/불량/오배송) |

### 조회 순서

| 순서 | 유형 | 데이터 | 조회 조건 | 필요 Property |
|------|------|--------|----------|---------------|
| 1 | Sheet | incidents | status != "복구" | incident_type, customer_message |
| 2 | Table | orders | order_number 일치 | order_id, order_status |
| 3 | Table | order_items | order_id 일치 | product_name, item_status, delivered_at |
| 4 | Sheet | return_policy | reason_type 일치 | eligible_days, return_fee_payer, return_fee_amount, refund_sla, template_message |

### 응답 분기

| 조건 | 응답 방식 | 템플릿 ID |
|------|----------|-----------|
| order_number 없음 | 주문번호 입력 요청 | — |
| 수령 후 eligible_days 이내 | 반품 가능 안내 + 절차 | TMPL_RETURN_ELIGIBLE |
| 수령 후 eligible_days 초과 | 기간 경과 안내 | TMPL_RETURN_EXPIRED |
| reason = 불량/오배송 | 무료 반품 안내 + 증빙 요청 | TMPL_RETURN_DEFECT |
| reason = 단순변심 | 반품비 안내 | TMPL_RETURN_CHANGE |
| 이미 반품 진행 중 | 현재 진행 상태 안내 | TMPL_RETURN_STATUS |

### 반품비 안내 규칙

| 사유 | 비용 부담 | 금액 |
|------|----------|------|
| 단순변심 | 고객 | 편도 3,000원 / 왕복 6,000원 |
| 불량 | 판매자 | 무료 |
| 오배송 | 판매자 | 무료 |

### 후속 버튼

| 상태 | 버튼 |
|------|------|
| 반품 가능 | [반품 신청하기] [교환 신청하기] [상담원 연결] |
| 기간 경과 | [상담원 연결] [다른 문의] |
| 불량/오배송 | [사진 첨부하기] [상담원 연결] |

---

## 복합 Intent 처리

하나의 질문에 여러 Intent가 포함된 경우.

### 예시: "쿠폰 적용 안 되어서 주문 취소하고 싶어요"

| 감지 Intent | 우선순위 |
|------------|---------|
| coupon (쿠폰 문의) | 2순위 (원인) |
| return (취소/반품) | 1순위 (목적) |

**처리 방식**: 1순위 Intent로 파이프라인 실행하되, 2순위 관련 데이터도 함께 조회.

### 복합 조회 매핑

| 복합 패턴 | 조회 데이터 |
|----------|-----------|
| coupon + return | event_rules + user_coupons + orders + return_policy |
| shipping + complaint | orders + shipments + (이관 점수 가산) |
| return + complaint | orders + order_items + return_policy + (이관 점수 가산) |
