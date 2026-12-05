import { useMemo, useState } from "react";
import {
  CartesianGrid, Line, LineChart, ReferenceDot, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import RiskGauge from "../components/RiskGauge";
import { Badge, Card, ErrorBox, Loading, Select } from "../components/ui";
import { dec, pct, riskLevel } from "../lib/format";
import { useJson } from "../lib/useJson";

const DAYS = [
  { value: "weekday", label: "Senin–Jumat" },
  { value: "saturday", label: "Sabtu" },
  { value: "sunday", label: "Minggu" },
];

export default function CancelRiskPage() {
  const { status, data, error } = useJson("cancel_risk.json");
  const [scenario, setScenario] = useState("perbaikan");
  const [day, setDay] = useState("weekday");
  const [hour, setHour] = useState(19);
  const [respIdx, setRespIdx] = useState(7); // 12 jam

  const curve = useMemo(() => {
    if (!data) return [];
    const probs = data.grid[scenario][day][String(hour)];
    return data.response_hours.map((h, i) => ({ hours: h, risk: probs[i] }));
  }, [data, scenario, day, hour]);

  if (status === "loading") return <Loading />;
  if (status === "error")
    return <ErrorBox error={error} hint="Jalankan `python admin-dashboard/prep.py` untuk membuat file data, lalu muat ulang halaman." />;

  const current = curve[respIdx];
  const level = riskLevel(current.risk, data.threshold);
  const fastest = curve[0].risk;
  const working = day !== "sunday" && hour >= 8 && hour <= 16;
  const model = data.model_comparison.find((m) => m.model === "Gradient Boosting");

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-lg font-bold text-navy">Risiko inquiry batal</h2>
        <p className="text-sm text-ink-2">Coba ubah kondisi inquiry untuk melihat seberapa cepat pesan perlu dibalas</p>
      </div>

      <div className="grid gap-5 lg:grid-cols-[320px_1fr]">
        <Card title="Kondisi inquiry">
          <div className="space-y-4">
            <Select
              label="Jenis pesanan"
              value={scenario}
              onChange={setScenario}
              options={data.scenarios.map((s) => ({ value: s.key, label: s.label }))}
            />
            <Select label="Hari masuk" value={day} onChange={setDay} options={DAYS} />
            <label className="block text-[13px] font-medium text-ink-2">
              <span className="flex justify-between">
                Jam masuk <span className="tabular text-sm font-semibold text-navy">{String(hour).padStart(2, "0")}.00</span>
              </span>
              <input type="range" min={0} max={23} value={hour} onChange={(e) => setHour(Number(e.target.value))} className="mt-2 w-full accent-brand" />
            </label>
            <label className="block text-[13px] font-medium text-ink-2">
              <span className="flex justify-between">
                Dibalas setelah <span className="tabular text-sm font-semibold text-navy">{dec(data.response_hours[respIdx])} jam</span>
              </span>
              <input
                type="range"
                min={0}
                max={data.response_hours.length - 1}
                value={respIdx}
                onChange={(e) => setRespIdx(Number(e.target.value))}
                className="mt-2 w-full accent-brand"
              />
            </label>
          </div>
        </Card>

        <Card>
          <div className="grid items-center gap-6 md:grid-cols-[minmax(220px,300px)_1fr]">
            <div>
              <RiskGauge value={current.risk} threshold={data.threshold} label={`peluang batal, risiko ${level.label.toLowerCase()}`} />
              <p className="mt-3 rounded-xl bg-brand-soft px-3 py-2.5 text-[13px] leading-relaxed text-navy">
                Dibalas dalam {dec(data.response_hours[0])} jam, peluangnya turun ke <b>{pct(fastest)}</b>.
                {!working && " Inquiry ini masuk di luar jam kerja, jadi balasan otomatis yang mengarahkan ke katalog akan membantu."}
              </p>
            </div>
            <div>
              <p className="text-[15px] font-semibold text-ink">Peluang batal menurut lama respon</p>
              <p className="text-[13px] text-ink-2">Titik gelap menunjukkan pilihan saat ini</p>
              <ResponsiveContainer width="100%" height={240} className="mt-2">
                <LineChart data={curve} margin={{ top: 10, right: 16, left: -12, bottom: 4 }}>
                  <CartesianGrid stroke="#e7e7e7" vertical={false} />
                  <XAxis
                    dataKey="hours"
                    type="number"
                    domain={[0, 37]}
                    ticks={[0, 3, 6, 12, 18, 24, 36]}
                    tick={{ fontSize: 12, fill: "#5a6b80" }}
                    axisLine={{ stroke: "#c2c2c2" }}
                    tickLine={false}
                    label={{ value: "dibalas setelah (jam)", position: "insideBottom", offset: -2, fontSize: 11, fill: "#5a6b80" }}
                  />
                  <YAxis domain={[0, 0.7]} ticks={[0, 0.2, 0.4, 0.6]} tickFormatter={(v) => pct(v)} tick={{ fontSize: 12, fill: "#5a6b80" }} axisLine={false} tickLine={false} />
                  <Tooltip formatter={(v) => [pct(v), "Peluang batal"]} labelFormatter={(h) => `Dibalas setelah ${dec(h)} jam`} />
                  <ReferenceLine y={data.threshold} stroke="#9c9c9c" strokeDasharray="4 4" label={{ value: "batas berisiko", position: "insideTopRight", fontSize: 11, fill: "#5a6b80" }} />
                  <Line dataKey="risk" stroke="#257de0" strokeWidth={2} dot={{ r: 3 }} activeDot={{ r: 5 }} />
                  <ReferenceDot x={current.hours} y={current.risk} r={7} fill="#0c2d57" stroke="#fff" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </Card>
      </div>

      <Card
        title="Inquiry yang perlu dibalas lebih dulu"
        subtitle="Contoh dari data uji Sep–Nov 2026, diurutkan dari risiko tertinggi. Kolom terakhir adalah hasil sebenarnya."
      >
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] whitespace-nowrap text-left text-sm">
            <thead className="border-b border-line bg-page text-xs text-ink-2">
              <tr>
                <th className="py-2.5 pr-3 pl-2 font-semibold">Order</th>
                <th className="py-2 pr-3 font-medium">Masuk</th>
                <th className="py-2 pr-3 font-medium">Jenis</th>
                <th className="py-2 pr-3 font-medium">Pelanggan</th>
                <th className="py-2 pr-3 text-right font-medium">Dibalas (jam)</th>
                <th className="py-2 pr-3 text-right font-medium">Risiko</th>
                <th className="py-2 font-medium">Status akhir</th>
              </tr>
            </thead>
            <tbody>
              {data.priority_examples.map((r) => {
                const lv = riskLevel(r.risk, data.threshold);
                return (
                  <tr key={r.order_id} className="border-b border-line/70 last:border-0">
                    <td className="tabular py-2.5 pr-3 pl-2 font-semibold text-navy">{r.order_id}</td>
                    <td className="py-2 pr-3 tabular">{r.date}</td>
                    <td className="py-2 pr-3">{r.scenario}</td>
                    <td className="py-2 pr-3 text-ink-2">{r.sector}, {r.city}</td>
                    <td className="py-2 pr-3 text-right tabular">{dec(r.response_hours)}</td>
                    <td className="py-2 pr-3 text-right">
                      <span className={`font-medium tabular ${lv.text}`}>{pct(r.risk)}</span>
                    </td>
                    <td className="py-2">
                      <Badge className={r.status === "batal" ? "bg-critical/10 text-critical" : "bg-good/10 text-[#006c10]"}>{r.status}</Badge>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </Card>

      {model && (
        <p className="text-xs text-ink-2">
          Model: {data.model}. Pada data uji: F1 kelas batal {dec(model.f1, 2)}, ROC-AUC {dec(model.roc_auc, 2)}. Dilatih dengan data
          sintetis, sehingga angka peluang hanya ilustrasi.
        </p>
      )}
    </div>
  );
}
