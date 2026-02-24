# PRD-001: MVP 채팅 파이프라인

## Phase
MVP

## 목적
배송/쿠폰/반품 3개 Intent에 대해 Mock 데이터 기반으로 파이프라인이 동작하는 것을 검증한다.

## 범위
### 포함
- L1~L9 레이어 순차 실행
- 3개 Intent 분류 (shipping, coupon, return)
- JSON 기반 Mock 데이터 조회
- 웹 채팅 UI (메시지, 버튼, 입력폼)
- 키워드 기반 의도 분류 (LLM 없이)
- 정규식 기반 엔티티 추출

### 미포함
- LLM 연동 (GPT-4o)
- 실제 DB/API 연동
- 기억 계층 (Memory)
- 말투 엔진 (Tone)
- 응답 검증 (L8.5)
- 관리자 화면

## 연관 레이어
| 레이어 | 구현 수준 |
|--------|----------|
| L1 질문수신 | 웹 채널 only |
| L2 의도분류 | 키워드 기반 (LLM 미사용) |
| L3 엔티티추출 | 정규식 기반 |
| L4 데이터검색 | JSON 파일 직접 조회 |
| L5 문맥결합 | 현재 세션 대화만 |
| L6 정책/권한 | 기본 규칙만 |
| L7 이관판단 | 점수 기반 (단순화) |
| L8 응답구성 | 템플릿 + 단순 톤 (polite/apologetic) |
| L8.5 응답검증 | 미구현 (bypass) |
| L9 클로징UI | 웹 포맷만 |

## 데이터
- Sheet: event_rules.json, return_policy.json, templates.json, incidents.json, faq_guides.json
- Table: mock_orders.json, mock_order_items.json, mock_shipments.json, mock_coupons.json

## API
- `POST /chat/query` — 메인 채팅 엔드포인트
- `GET /health` — 서버 상태 확인

## 완료 기준
- [ ] "배송 언제 와요?" → 주문/배송 상태 응답
- [ ] "쿠폰 적용이 안 돼요" → 조건 분기 응답
- [ ] "반품하고 싶어요" → 정책 안내 응답
- [ ] 엔티티 부족 시 입력폼 요청
- [ ] 이관 조건 충족 시 상담사 연결 안내
- [ ] 프론트엔드 채팅 UI 동작
