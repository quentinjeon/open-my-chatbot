"use client";

import { useState, useCallback } from "react";
import { chatQuery } from "@/lib/api-client";

export interface Message {
  id: string;
  sender: "user" | "bot";
  text: string;
  buttons?: { label: string; action: string }[];
  onButtonClick?: (action: string) => void;
  timestamp: Date;
}

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);

  const addMessage = useCallback(
    (sender: "user" | "bot", text: string, buttons?: Message["buttons"]) => {
      const msg: Message = {
        id: `${Date.now()}_${Math.random().toString(36).slice(2)}`,
        sender,
        text,
        buttons,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, msg]);
      return msg;
    },
    []
  );

  const sendMessage = useCallback(
    async (text: string) => {
      addMessage("user", text);
      setIsLoading(true);

      try {
        const result = await chatQuery({
          message: text,
          user_key: "test_user_001",
          channel: "web",
          conversation_id: conversationId ?? undefined,
        });

        setConversationId(result.conversation_id);

        const botButtons = result.response.buttons?.map((b) => ({
          label: b.label,
          action: b.action,
        }));

        addMessage("bot", result.response.bubble_text ?? "", botButtons);
      } catch {
        addMessage("bot", "죄송합니다. 일시적인 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.");
      } finally {
        setIsLoading(false);
      }
    },
    [addMessage, conversationId]
  );

  return { messages, isLoading, sendMessage };
}
