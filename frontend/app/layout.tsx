import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "커머스 상담 챗봇",
  description: "데이터 출처 기반 CS 상담 챗봇",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ko">
      <body className="min-h-screen bg-gray-50 antialiased">{children}</body>
    </html>
  );
}
