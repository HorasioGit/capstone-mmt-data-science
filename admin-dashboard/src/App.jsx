import { useState } from "react";
import Logo from "./components/Logo";
import CancelRiskPage from "./pages/CancelRiskPage";
import OverviewPage from "./pages/OverviewPage";
import RecommendationPage from "./pages/RecommendationPage";

const TABS = [
  { key: "overview", label: "Ringkasan", Page: OverviewPage },
  { key: "recommendation", label: "Rekomendasi produk", Page: RecommendationPage },
  { key: "risk", label: "Risiko batal", Page: CancelRiskPage },
];

export default function App() {
  const [tab, setTab] = useState("overview");
  const { Page } = TABS.find((t) => t.key === tab);

  return (
    <div className="min-h-screen">
      <header className="bg-navy text-white">
        <div className="mx-auto max-w-7xl px-4 pt-6 pb-5 sm:px-6">
          <div className="flex items-center gap-3">
            <Logo />
            <div>
              <h1 className="text-xl font-bold tracking-tight sm:text-2xl">Dashboard Admin</h1>
              <p className="text-sm text-white/70">CV. Mitra Mulia Teknik, Surabaya</p>
            </div>
          </div>

          <nav className="mt-6 flex w-fit max-w-full gap-1 overflow-x-auto rounded-xl bg-white/10 p-1" aria-label="Menu dashboard">
            {TABS.map((t) => (
              <button
                key={t.key}
                type="button"
                onClick={() => setTab(t.key)}
                aria-current={tab === t.key ? "page" : undefined}
                className={`whitespace-nowrap rounded-lg px-4 py-2 text-sm font-semibold transition-colors ${
                  tab === t.key ? "bg-white text-navy shadow-sm" : "text-white/75 hover:bg-white/10 hover:text-white"
                }`}
              >
                {t.label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <div className="border-b border-warning/40 bg-[#fff8e6]">
        <p role="note" className="mx-auto max-w-7xl px-4 py-2.5 text-[13px] text-ink sm:px-6">
          <b>Data contoh (sintetis).</b> Data pesanan dibuat tim untuk demonstrasi karena UMKM belum memiliki catatan digital, jadi
          angkanya bukan kondisi bisnis sebenarnya. Data produk berasal dari UMKM.
        </p>
      </div>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        <Page />
      </main>

      <footer className="mx-auto max-w-7xl px-4 pb-8 text-xs text-ink-2 sm:px-6">
        Capstone Asah 2026 · A26-CS121
      </footer>
    </div>
  );
}
