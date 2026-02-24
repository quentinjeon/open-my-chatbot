"use client";

import { ChatWindow } from "./components/ChatWindow";
import { InputArea } from "./components/InputArea";
import { useChat } from "./hooks/useChat";

export default function ChatPage() {
  const { messages, isLoading, sendMessage } = useChat();

  return (
    <div className="flex h-screen flex-col bg-white">
      {/* 헤더 */}
      <header className="flex items-center border-b border-gray-200 bg-white px-4 py-3">
        <h1 className="text-lg font-semibold text-gray-900">상담 채팅</h1>
      </header>

      {/* 대화 영역 */}
      <ChatWindow messages={messages} isLoading={isLoading} />

      {/* 입력 영역 */}
      <InputArea onSend={sendMessage} isLoading={isLoading} />
    </div>
  );
}
