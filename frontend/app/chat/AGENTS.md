# 채팅 화면 안내

고객이 사용하는 채팅 인터페이스입니다.

## 구성

| 파일 | 역할 |
|------|------|
| page.tsx | 채팅 페이지 메인 |
| components/ChatWindow.tsx | 대화 목록 표시 (스크롤 영역) |
| components/MessageBubble.tsx | 개별 메시지 말풍선 |
| components/QuickButtons.tsx | 빠른선택 버튼 (말풍선 아래) |
| components/InputArea.tsx | 텍스트 입력 + 전송 버튼 |
| hooks/useChat.ts | 채팅 상태 관리, API 호출 |

## API 연동

- `POST /chat/query` → backend 9개 레이어 파이프라인 실행
- 요청: `{ message, user_key, channel, conversation_id }`
- 응답: `{ conversation_id, response: { bubble_text, buttons[], form_schema }, metadata }`
- 상세: docs/api-spec.md

## UI 규칙

- 봇 메시지: 좌측 정렬, 회색 배경 (`bg-gray-100`)
- 사용자 메시지: 우측 정렬, 파란 배경 (`bg-blue-500 text-white`)
- 빠른선택 버튼: 말풍선 아래 가로 나열, 클릭 시 해당 action 전송
- 입력폼: form_schema가 있으면 인라인 폼 표시
- 로딩 상태: 봇 말풍선에 타이핑 인디케이터
