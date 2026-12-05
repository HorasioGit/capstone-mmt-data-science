import { useMemo, useState } from "react";
import {
  Bar, BarChart, CartesianGrid, Cell, LabelList, Legend, Line, LineChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { Card, ErrorBox, Loading, Select, StatStrip } from "../components/ui";
import { dec, monthLabel, num, pct, rupiah } from "../lib/format";
import { useJson } from "../lib/useJson";

const AXIS = { fontSize: 12, fill: "#666666" };
const BUCKETS = [
  { label: "< 1 jam", max: 1, color: "#0aac23" },
  { label: "1–3 jam", max: 3, color: "#0aac23" },
  { label: "3–6 jam", max: 6, color: "#fbb315" },
  { label: "6–12 jam", max: 12, color: "#fbb315" },
  { label: "12–24 jam", max: 24, color: "#dc3c3d" },
  { label: "> 24 jam", max: Infinity, color: "#dc3c3d" },
];

function median(arr) {
  if (!arr.length) return 0;
  const s = [...arr].sort((a, b) => a - b);
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

function periodStart(preset, lastDate) {
  const d = new Date(lastDate);
  if (preset === "last3") return new Date(d.getFullYear(), d.getMonth() - 2, 1);
  if (preset === "last6") return new Date(d.getFullYear(), d.getMonth() - 5, 1);
  if (preset === "2025") return new Date(2025, 0, 1);
  if (preset === "2026") return new Date(2026, 0, 1);
  return null;
}

function Legend2() {
  return (
    <div className="flex gap-3 text-xs text-ink-2">
      <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-series-1" />Produk</span>
      <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-series-2" />Jasa</span>
    </div>
  );
}

export default function OverviewPage() {
  const { status, data, error } = useJson("dashboard.json");
  const [period, setPeriod] = useState("all");
  const [category, setCategory] = useState("all");

  const view = useMemo(() => {
    if (!data) return null;
    const [SELESAI, BATAL] = [data.status_labels.indexOf("selesai"), data.status_labels.indexOf("batal")];
    const lastDate = data.orders.reduce((m, o) => (o[0] > m ? o[0] : m), "");
    const start = periodStart(period, lastDate);
    const end = period === "2025" ? new Date(2025, 11, 31) : null;

    const keep = data.orders.map((o) => {
      const d = new Date(o[0]);
      return (!start || d >= start) && (!end || d <= end) && (category === "all" || o[1] === Number(category));
    });
    const rows = data.orders.filter((_, i) => keep[i]);
    const closed = rows.filter((o) => o[2] !== data.status_labels.indexOf("proses"));
    const done = rows.filter((o) => o[2] === SELESAI);

    const monthly = {};
    rows.forEach((o) => {
      const m = o[0].slice(0, 7);
      monthly[m] ??= { month: m, order: 0, selesai: 0 };
      monthly[m].order += 1;
      if (o[2] === SELESAI) monthly[m].selesai += 1;
    });

    const itemCount = {};
    data.lines.forEach(([oi, ii]) => {
      if (keep[oi]) itemCount[ii] = (itemCount[ii] ?? 0) + 1;
    });
    const topItems = Object.entries(itemCount)
      .map(([ii, n]) => ({ ...data.items[ii], n }))
      .sort((a, b) => b.n - a.n)
      .slice(0, 8);

    const buckets = BUCKETS.map((b) => ({ ...b, total: 0, batal: 0 }));
    closed.forEach((o) => {
      const b = buckets.find((x) => o[4] <= x.max);
      b.total += 1;
      if (o[2] === BATAL) b.batal += 1;
    });

    return {
      total: rows.length,
      completion: closed.length ? done.length / closed.length : 0,
      value: done.reduce((s, o) => s + o[3], 0),
      medianResponse: median(rows.map((o) => o[4])),
      outside: rows.length ? rows.filter((o) => !o[5]).length / rows.length : 0,
      monthly: Object.values(monthly).sort((a, b) => a.month.localeCompare(b.month)),
      topItems,
      buckets: buckets.map((b) => ({ ...b, rate: b.total ? b.batal / b.total : 0 })),
    };
  }, [data, period, category]);

  if (status === "loading") return <Loading />;
  if (status === "error")
    return <ErrorBox error={error} hint="Jalankan `python admin-dashboard/prep.py` untuk membuat file data, lalu muat ulang halaman." />;

  const empty = view.total === 0;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-navy">Permintaan pelanggan</h2>
          <p className="text-sm text-ink-2">Order dan inquiry yang masuk lewat WhatsApp, telepon, dan datang langsung</p>
        </div>
        <div className="flex flex-wrap items-end gap-3">
        <Select
          label="Periode"
          value={period}
          onChange={setPeriod}
          options={[
            { value: "all", label: "Semua data" },
            { value: "last3", label: "3 bulan terakhir" },
            { value: "last6", label: "6 bulan terakhir" },
            { value: "2026", label: "Tahun 2026" },
            { value: "2025", label: "Tahun 2025" },
          ]}
        />
        <Select
          label="Kategori layanan"
          value={category}
          onChange={setCategory}
          options={[{ value: "all", label: "Semua kategori" }, ...data.categories.map((c, i) => ({ value: String(i), label: c }))]}
        />
        </div>
      </div>

      {empty ? (
        <ErrorBox error={{ message: "Tidak ada order untuk filter ini." }} hint="Coba pilih periode atau kategori lain." />
      ) : (
        <>
          <StatStrip
            items={[
              { label: "Total order", value: num(view.total) },
              { label: "Order selesai", value: pct(view.completion), hint: "dari order yang sudah berakhir" },
              { label: "Nilai order selesai", value: rupiah(view.value) },
              { label: "Median waktu respon", value: `${dec(view.medianResponse)} jam`, emphasis: true },
              { label: "Masuk di luar jam kerja", value: pct(view.outside), hint: "di luar Senin–Sabtu 08.00–17.00" },
            ]}
          />

          <Card title="Jumlah order per bulan">
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={view.monthly} margin={{ top: 8, right: 16, left: -12, bottom: 0 }}>
                <CartesianGrid stroke="#e7e7e7" vertical={false} />
                <XAxis dataKey="month" tickFormatter={monthLabel} tick={AXIS} axisLine={{ stroke: "#c2c2c2" }} tickLine={false} />
                <YAxis tick={AXIS} axisLine={false} tickLine={false} allowDecimals={false} />
                <Tooltip labelFormatter={monthLabel} />
                <Legend iconType="plainline" wrapperStyle={{ fontSize: 12 }} />
                <Line dataKey="order" name="Semua order" stroke="#257de0" strokeWidth={2} dot={{ r: 3 }} activeDot={{ r: 5 }} />
                <Line dataKey="selesai" name="Order selesai" stroke="#f47230" strokeWidth={2} dot={{ r: 3 }} activeDot={{ r: 5 }} />
              </LineChart>
            </ResponsiveContainer>
          </Card>

          <div className="grid gap-5 lg:grid-cols-2">
            <Card title="Item paling sering dipesan" subtitle="Jumlah order yang memuat item tersebut" action={<Legend2 />}>
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={view.topItems} layout="vertical" margin={{ top: 0, right: 32, left: 8, bottom: 0 }}>
                  <XAxis type="number" hide />
                  <YAxis type="category" dataKey="name" width={190} tick={{ fontSize: 10, fill: "#666666" }} axisLine={false} tickLine={false} />
                  <Tooltip formatter={(v) => [`${v} order`, "Dipesan"]} />
                  <Bar dataKey="n" radius={[0, 4, 4, 0]} barSize={16}>
                    {view.topItems.map((d) => (
                      <Cell key={d.id} fill={d.type === "jasa" ? "#f47230" : "#257de0"} />
                    ))}
                    <LabelList dataKey="n" position="right" fontSize={11} fill="#666666" />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </Card>

            <Card title="Tingkat batal menurut lama respon" subtitle="Makin lama pesan pertama dibalas, makin banyak order batal">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={view.buckets} margin={{ top: 20, right: 8, left: -12, bottom: 0 }}>
                  <CartesianGrid stroke="#e7e7e7" vertical={false} />
                  <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#666666" }} axisLine={{ stroke: "#c2c2c2" }} tickLine={false} />
                  <YAxis tickFormatter={(v) => pct(v)} tick={AXIS} axisLine={false} tickLine={false} />
                  <Tooltip formatter={(v, _, p) => [`${pct(v, 1)} (${p.payload.batal} dari ${p.payload.total} order)`, "Batal"]} />
                  <Bar dataKey="rate" radius={[4, 4, 0, 0]} barSize={36}>
                    {view.buckets.map((b) => (
                      <Cell key={b.label} fill={b.color} />
                    ))}
                    <LabelList dataKey="rate" position="top" formatter={(v) => pct(v)} fontSize={11} fill="#191919" />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
