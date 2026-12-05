import { useMemo, useState } from "react";
import RelatedProducts from "../components/RelatedProducts";
import { Badge, Card, ErrorBox, Loading } from "../components/ui";
import { pct, rupiah } from "../lib/format";
import { useJson } from "../lib/useJson";

export default function RecommendationPage() {
  const { status, data, error } = useJson("recommendations.json");
  const [query, setQuery] = useState("");
  const [selectedId, setSelectedId] = useState(14); // OLI KAESER
  const [limit, setLimit] = useState(5);

  const filtered = useMemo(() => {
    if (!data) return [];
    const q = query.trim().toLowerCase();
    return q ? data.products.filter((p) => `${p.name} ${p.subcategory} ${p.brand}`.toLowerCase().includes(q)) : data.products;
  }, [data, query]);

  if (status === "loading") return <Loading />;
  if (status === "error")
    return <ErrorBox error={error} hint="Jalankan `python admin-dashboard/prep.py` untuk membuat file data, lalu muat ulang halaman." />;

  const product = data.products.find((p) => p.id === selectedId) ?? data.products[0];
  const best = data.model_comparison.find((m) => m.model.includes("+ aturan merek"));

  return (
    <div className="grid gap-5 lg:grid-cols-[300px_1fr]">
      <Card title="Pilih produk" subtitle={`${data.products.length} produk di katalog`}>
        <input
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Cari nama, kategori, atau merek..."
          className="w-full rounded-xl border border-line bg-page px-3 py-2.5 text-sm focus:border-brand focus:bg-white focus:outline-none"
        />
        <ul className="mt-3 max-h-[440px] space-y-1 overflow-y-auto pr-1">
          {filtered.map((p) => (
            <li key={p.id}>
              <button
                type="button"
                onClick={() => setSelectedId(p.id)}
                className={`w-full rounded-xl px-3 py-2 text-left text-sm transition-colors ${
                  p.id === product.id ? "bg-navy text-white" : "hover:bg-brand-soft"
                }`}
              >
                <span className="block font-medium leading-snug">{p.name}</span>
                <span className={`block text-xs ${p.id === product.id ? "text-white/80" : "text-ink-2"}`}>{p.subcategory}</span>
              </button>
            </li>
          ))}
          {!filtered.length && <li className="px-3 py-2 text-sm text-ink-2">Tidak ada produk yang cocok.</li>}
        </ul>
      </Card>

      <div className="space-y-5">
        <section className="rounded-2xl bg-navy p-6 text-white">
          <div className="flex flex-wrap gap-2">
            <Badge className="bg-white/15 text-white">{product.category}</Badge>
            <Badge className="bg-white/15 text-white">{product.subcategory}</Badge>
            <Badge className="bg-white/15 text-white">{product.brand.startsWith("UMUM") ? "Cocok untuk berbagai merek" : `Merek ${product.brand}`}</Badge>
          </div>
          <h2 className="mt-3 text-2xl font-bold tracking-tight">{product.name}</h2>
          <p className="mt-2 max-w-[70ch] text-sm leading-relaxed text-white/80">{product.description}</p>
          <p className="mt-3 text-xs text-white/60">Harga estimasi (asumsi tim): {rupiah(product.price_estimate)}</p>
        </section>

        <Card
          title="Produk dan jasa terkait"
          subtitle="Rekomendasi yang tampil di halaman detail produk katalog. Klik produk untuk melihat rekomendasinya."
        >
          <div className="mb-4 flex items-center gap-3 text-[13px] text-ink-2">
            Tampilkan
            <input type="range" min={3} max={10} value={limit} onChange={(e) => setLimit(Number(e.target.value))} className="accent-brand" />
            <span className="tabular font-semibold text-navy">{limit} item</span>
          </div>
          <RelatedProducts productId={product.id} data={data} limit={limit} onSelect={(p) => p && setSelectedId(p.id)} />
        </Card>

        {best && (
          <p className="text-xs text-ink-2">
            Model: hybrid (sering dipesan bersama + kemiripan produk + filter merek). Pada data uji: recall@5 {pct(best["recall@5"])},
            hit rate@5 {pct(best["hit_rate@5"])}, rekomendasi salah merek {pct(best.salah_merek)}. Pola pesanan berasal dari data sintetis.
          </p>
        )}
      </div>
    </div>
  );
}
