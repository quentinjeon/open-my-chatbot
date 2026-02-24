# Data 폴더 안내

운영팀이 관리하는 정적 데이터(Sheet)와 개발용 Mock 데이터가 저장됩니다.

## 파일 분류

### Sheet 데이터 (운영팀 관리)
| 파일 | 용도 | 관리 주체 |
|------|------|----------|
| event_rules.json | 이벤트/프로모션 규칙 | 마케팅팀 |
| return_policy.json | 교환/반품 정책 | 운영팀 |
| templates.json | 상담 응답 템플릿 | CS팀 |
| incidents.json | 장애/공지 | 운영/개발팀 |
| faq_guides.json | 상품 FAQ (Phase 2) | CS팀 |

### Mock 데이터 (개발용, Phase 2에서 DB로 교체)
| 파일 | 용도 |
|------|------|
| mock_orders.json | 주문 테스트 데이터 |
| mock_order_items.json | 주문상품 테스트 데이터 |
| mock_shipments.json | 배송 테스트 데이터 |
| mock_coupons.json | 쿠폰 테스트 데이터 |

## 규칙
- JSON 스키마는 docs/data-dictionary.md를 기준으로 작성
- 운영 데이터 수정 시 스키마 변경 금지 (필드 추가만 허용)
- Mock 데이터는 다양한 케이스를 포함하도록 작성
