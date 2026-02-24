export default function AdminPage() {
  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-gray-900">관리자 대시보드</h1>
      <p className="mt-2 text-gray-500">Phase 2에서 구현 예정입니다.</p>

      <div className="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {[
          { title: "이벤트 관리", desc: "프로모션/쿠폰 규칙", href: "/admin/events" },
          { title: "정책 관리", desc: "교환/반품 정책", href: "/admin/policies" },
          { title: "템플릿 관리", desc: "상담 응답 템플릿", href: "/admin/templates" },
          { title: "장애/공지", desc: "시스템 장애 및 공지", href: "/admin/incidents" },
          { title: "상담 로그", desc: "감사 로그 조회", href: "/admin/logs" },
        ].map((item) => (
          <div
            key={item.href}
            className="rounded-lg border border-gray-200 bg-white p-6 hover:border-blue-300 transition-colors"
          >
            <h2 className="text-lg font-semibold text-gray-900">{item.title}</h2>
            <p className="mt-1 text-sm text-gray-500">{item.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
