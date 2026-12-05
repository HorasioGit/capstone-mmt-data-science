export const pct = (v, d = 0) => `${(v * 100).toLocaleString("id-ID", { maximumFractionDigits: d })}%`;
export const num = (v) => v.toLocaleString("id-ID");
export const dec = (v, d = 1) => v.toLocaleString("id-ID", { maximumFractionDigits: d });

export function rupiah(v) {
  if (v >= 1e9) return `Rp${(v / 1e9).toLocaleString("id-ID", { maximumFractionDigits: 2 })} M`;
  if (v >= 1e6) return `Rp${(v / 1e6).toLocaleString("id-ID", { maximumFractionDigits: 0 })} jt`;
  return `Rp${num(Math.round(v))}`;
}

const BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
export function monthLabel(ym) {
  const [y, m] = ym.split("-");
  return `${BULAN[Number(m) - 1]} ${y.slice(2)}`;
}

export function riskLevel(p, threshold) {
  if (p >= Math.max(threshold, 0.35)) return { label: "Tinggi", color: "bg-critical", text: "text-critical" };
  if (p >= threshold) return { label: "Sedang", color: "bg-serious", text: "text-serious" };
  return { label: "Rendah", color: "bg-good", text: "text-good" };
}
