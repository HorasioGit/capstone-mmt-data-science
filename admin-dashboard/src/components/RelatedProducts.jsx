import { Badge } from "./ui";

const REASON_STYLE = {
  "Sering dipesan bersama": "bg-brand-soft text-brand",
  "Layanan terkait": "bg-series-2/10 text-[#b84a12]",
  "Merek kompatibel sama": "bg-good/10 text-[#006c10]",
  "Produk serupa": "bg-line text-ink-2",
  "Produk terkait": "bg-line text-ink-2",
};

/**
 * Daftar rekomendasi untuk satu produk.
 * Bisa dipakai ulang di halaman detail katalog:
 *   <RelatedProducts productId={14} data={recommendationsJson} limit={5} onSelect={(item) => ...} />
 */
export default function RelatedProducts({ productId, data, limit = 5, onSelect }) {
  const recs = (data.recommendations[String(productId)] ?? []).slice(0, limit);
  const byId = {
    product: Object.fromEntries(data.products.map((p) => [p.id, p])),
    service: Object.fromEntries(data.services.map((s) => [s.id, s])),
  };

  if (!recs.length) return <p className="text-sm text-ink-2">Belum ada rekomendasi untuk produk ini.</p>;

  return (
    <ul className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
      {recs.map((r) => {
        const item = byId[r.item_type][r.id];
        return (
          <li key={`${r.item_type}-${r.id}`}>
            <button
              type="button"
              onClick={() => onSelect?.(r.item_type === "product" ? item : null)}
              disabled={r.item_type !== "product" || !onSelect}
              className="flex h-full w-full flex-col items-start gap-2 rounded-xl border border-line bg-white p-3.5 text-left transition-colors enabled:hover:border-brand enabled:hover:bg-brand-soft/40 disabled:cursor-default"
            >
              <div className="flex w-full items-center justify-between gap-2">
                <span className="text-xs font-medium text-ink-2">{r.item_type === "service" ? "Jasa" : "Produk"}</span>
                <span className="tabular flex h-6 w-6 items-center justify-center rounded-full bg-page text-xs font-semibold text-navy">{r.rank}</span>
              </div>
              <p className="text-sm font-semibold leading-snug text-navy">{item?.name ?? `ID ${r.id}`}</p>
              <Badge className={REASON_STYLE[r.reason] ?? "bg-line text-ink-2"}>{r.reason}</Badge>
            </button>
          </li>
        );
      })}
    </ul>
  );
}
