# Tools 폴더 안내 (레거시 — providers로 이관 중)

⚠️ 이 폴더의 기능은 `backend/providers/` + `backend/databus/`로 이관 중입니다.
신규 데이터 조회 기능은 Provider로 구현하세요.

## 현재 파일 목록

| 파일 | 역할 | 데이터 출처 | 대응 Provider |
|------|------|-----------|--------------|
| sheet_service.py | Sheet 데이터 조회 (JSON) | backend/data/*.json | JSONProvider |
| order_service.py | 주문 데이터 조회 (Mock) | backend/data/mock_orders.json | JSONProvider |
| shipment_service.py | 배송 데이터 조회 (Mock) | backend/data/mock_shipments.json | JSONProvider |
| coupon_service.py | 쿠폰 데이터 조회 (Mock) | backend/data/mock_coupons.json | JSONProvider |

## 이관 계획
- MVP에서는 기존 tools/ 함수 + 새 providers/ 모두 사용 가능
- Phase 2에서 L4가 DataBus만 사용하도록 전환
- 전환 완료 후 이 폴더 제거

## 참조 문서
- Provider 명세: `docs/provider-spec.md`
- 모듈 등록부: `docs/module-registry.md`
