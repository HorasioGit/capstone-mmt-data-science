// Lokasi file JSON hasil prep.py. Di repo web tim cukup ganti VITE_DATA_URL
// (misalnya ke endpoint backend) tanpa mengubah komponen.
const BASE = import.meta.env.VITE_DATA_URL ?? "/data";

export async function fetchJson(name) {
  const res = await fetch(`${BASE}/${name}`);
  if (!res.ok) throw new Error(`Gagal memuat ${name} (HTTP ${res.status})`);
  return res.json();
}
