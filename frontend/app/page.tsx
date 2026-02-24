import Link from "next/link";

export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-8 p-8">
      <h1 className="text-3xl font-bold text-gray-900">커머스 상담 챗봇</h1>
      <p className="text-gray-600">데이터 출처 기반 CS 상담 시스템</p>
      <div className="flex gap-4">
        <Link
          href="/chat"
          className="rounded-lg bg-blue-600 px-6 py-3 text-white hover:bg-blue-700 transition-colors"
        >
          채팅 시작
        </Link>
        <Link
          href="/admin"
          className="rounded-lg border border-gray-300 px-6 py-3 text-gray-700 hover:bg-gray-100 transition-colors"
        >
          관리자 화면
        </Link>
      </div>
    </main>
  );
}
