# API 명세 (API Specification)

## 개요

Backend(FastAPI)가 제공하는 REST API 목록.
Base URL: `http://localhost:8000`

---

## 1. 채팅 API

### POST /chat/query

고객 질문을 받아 9개 레이어 파이프라인을 실행하고 응답을 반환한다.

**Request**

```json
{
  "message": "배송 언제 와요?",
  "user_key": "naver_user_abc123",
  "channel": "naver_talktalk",
  "conversation_id": "conv_001"
}
```

| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|
| message | string | Y | 고객 질문 텍스트 |
| user_key | string | Y | 채널별 사용자 식별키 |
| channel | string | N | 채널 (기본: "web") |
| conversation_id | string | N | 대화 세션 ID (없으면 새로 생성) |

**Response (200)**

```json
{
  "conversation_id": "conv_001",
  "response": {
    "bubble_text": "주문하신 상품은 CJ대한통운으로 발송되었으며...",
    "buttons": [
      {"label": "배송 추적", "action": "track", "data": {"url": "..."}},
      {"label": "다른 문의", "action": "reset"},
      {"label": "상담원 연결", "action": "handoff"}
    ],
    "form_schema": null
  },
  "metadata": {
    "intent": "shipping",
    "intent_confidence": 0.92,
    "handoff": false,
    "sources_used": ["orders", "shipments"]
  }
}
```

| 필드 | 타입 | 설명 |
|------|------|------|
| conversation_id | string | 대화 세션 ID |
| response.bubble_text | string | 말풍선 텍스트 |
| response.buttons | array | 빠른선택 버튼 목록 |
| response.form_schema | object \| null | 입력폼 (추가 정보 필요 시) |
| metadata.intent | string | 분류된 의도 |
| metadata.handoff | boolean | 상담사 이관 여부 |
| metadata.sources_used | array | 사용된 데이터 출처 |

---

## 2. 컨텍스트 API (Phase 2)

### GET /context/user/{user_key}

고객 기본 정보 조회.

**Response (200)**

```json
{
  "user_id": "USR_001",
  "user_key": "naver_user_abc123",
  "name_masked": "전*섭",
  "member_grade": "VIP",
  "recent_orders_count": 5
}
```

### GET /context/order/{order_number}

주문 정보 조회.

**Response (200)**

```json
{
  "order_id": "ORD_001",
  "order_number": "20250224-00123",
  "order_status": "배송중",
  "items": [
    {"product_name": "봄 니트", "option_name": "베이지/M", "quantity": 1}
  ],
  "shipment": {
    "carrier_name": "CJ대한통운",
    "tracking_number": "1234567890",
    "status": "배송중",
    "estimated_delivery_date": "2025-02-25"
  }
}
```

---

## 3. 관리자 API (Phase 2)

### GET /admin/events

이벤트 규칙 목록 조회.

### POST /admin/events

이벤트 규칙 추가.

### PUT /admin/events/{event_id}

이벤트 규칙 수정.

### DELETE /admin/events/{event_id}

이벤트 규칙 삭제.

---

### GET /admin/policies

교환/반품 정책 목록 조회.

### POST /admin/policies

정책 추가.

### PUT /admin/policies/{policy_id}

정책 수정.

---

### GET /admin/templates

상담 템플릿 목록 조회.

### POST /admin/templates

템플릿 추가.

### PUT /admin/templates/{template_id}

템플릿 수정.

---

### GET /admin/incidents

장애/공지 목록 조회.

### POST /admin/incidents

장애/공지 등록.

### PUT /admin/incidents/{incident_id}

장애/공지 상태 업데이트 (발생→조치중→복구).

---

### GET /admin/logs

감사 로그 조회.

**Query Parameters**

| 파라미터 | 타입 | 설명 |
|---------|------|------|
| conversation_id | string | 대화 ID로 필터 |
| user_key | string | 사용자로 필터 |
| intent | string | Intent로 필터 |
| from_date | date | 시작일 |
| to_date | date | 종료일 |
| page | number | 페이지 (기본: 1) |
| limit | number | 건수 (기본: 20) |

---

## 4. 헬스체크

### GET /health

서버 상태 확인.

**Response (200)**

```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

---

## 에러 응답 형식

모든 에러는 아래 형식으로 반환.

```json
{
  "error": {
    "code": "ORDER_NOT_FOUND",
    "message": "주문을 찾을 수 없습니다.",
    "detail": "order_number: 20250224-99999"
  }
}
```

| HTTP 상태 | 사용 상황 |
|-----------|----------|
| 400 | 필수 파라미터 누락 |
| 404 | 리소스 없음 (주문, 사용자 등) |
| 500 | 서버 내부 오류 |
