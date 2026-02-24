/**
 * Backend API 호출 클라이언트.
 * 모든 API 호출은 이 파일을 통해서만 수행한다.
 * API 명세: docs/api-spec.md 참조
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

interface ChatQueryRequest {
  message: string;
  user_key: string;
  channel?: string;
  conversation_id?: string;
}

interface ChatQueryResponse {
  conversation_id: string;
  response: {
    bubble_text: string | null;
    buttons: { label: string; action: string; data?: Record<string, unknown> }[];
    form_schema: Record<string, unknown> | null;
  };
  metadata: {
    intent: string | null;
    intent_confidence: number;
    handoff: boolean;
    sources_used: string[];
  };
}

export async function chatQuery(req: ChatQueryRequest): Promise<ChatQueryResponse> {
  const res = await fetch(`${API_BASE}/chat/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    throw new Error(`API error: ${res.status}`);
  }

  return res.json();
}

export async function healthCheck(): Promise<{ status: string; version: string }> {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}
