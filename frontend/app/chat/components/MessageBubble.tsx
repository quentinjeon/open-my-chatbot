"use client";

import { QuickButtons } from "./QuickButtons";
import type { Message } from "../hooks/useChat";

interface MessageBubbleProps {
  message: Message;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.sender === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div className="max-w-[80%]">
        {/* 말풍선 */}
        <div
          className={`rounded-2xl px-4 py-3 whitespace-pre-wrap ${
            isUser
              ? "rounded-tr-sm bg-blue-500 text-white"
              : "rounded-tl-sm bg-gray-100 text-gray-900"
          }`}
        >
          {message.text}
        </div>

        {/* 빠른선택 버튼 (봇 메시지에만) */}
        {!isUser && message.buttons && message.buttons.length > 0 && (
          <QuickButtons
            buttons={message.buttons}
            onSelect={message.onButtonClick}
          />
        )}
      </div>
    </div>
  );
}
