# Dashboard Admin — CV. Mitra Mulia Teknik

Dashboard admin (read-only) untuk katalog digital: ringkasan permintaan pelanggan, rekomendasi produk katalog, dan simulasi risiko pesanan batal. Dibuat dengan React + Vite + Tailwind CSS + Recharts.

> Data pesanan adalah **data sintetis** untuk demonstrasi. Dashboard ini bukan CMS: tidak ada fitur tambah atau ubah produk.

## Isi

| Menu | Isi | Sumber data |
|---|---|---|
| Ringkasan | KPI, tren order per bulan, item terlaris, tingkat batal per lama respon. Filter periode dan kategori | `public/data/dashboard.json` |
| Rekomendasi Produk | Cari produk, lihat produk dan jasa terkait beserta alasannya | `public/data/recommendations.json` (dari `02_rekomendasi.ipynb`) |
| Risiko Batal | Simulasi peluang batal menurut jenis pesanan, waktu masuk, dan lama respon; contoh daftar prioritas balasan | `public/data/cancel_risk.json` (dari `03_prediksi_batal.ipynb`) |

## Alur data

```
Dataset/data/*.csv  ─┐
outputs/ (hasil      ├─> prep.py ─> public/data/*.json ─> React
notebook 02 dan 03) ─┘
```

Semua perhitungan dilakukan di Python (`prep.py`). React hanya membaca file JSON, jadi dashboard tidak membutuhkan server backend.

## Menjalankan di laptop

```bash
# 1. (dari folder Capstone Project) perbarui file JSON jika data atau model berubah
python admin-dashboard/prep.py

# 2. jalankan dashboard
cd admin-dashboard
npm install
npm run dev
```

Buka alamat yang muncul di terminal (biasanya http://localhost:5173).

`prep.py` membutuhkan pandas, numpy, scikit-learn, dan joblib (sudah ada di `requirements.txt` proyek). File JSON hasil `prep.py` sudah disertakan, jadi langkah 1 hanya perlu diulang bila data atau model berubah.

## Deploy ke Vercel

1. Push folder `Capstone Project` ke GitHub. Pastikan folder `admin-dashboard/public/data/` ikut ter-push.
2. Di vercel.com pilih **Add New → Project**, lalu pilih repo tersebut.
3. Isi pengaturan:
   - **Root Directory:** `admin-dashboard`
   - **Framework Preset:** Vite (biasanya terdeteksi otomatis)
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
4. Klik **Deploy**. Link dashboard akan muncul setelah build selesai.

Setiap kali file JSON diperbarui (jalankan `prep.py`, lalu commit dan push), Vercel otomatis membangun ulang dashboard.

## Integrasi ke web katalog (bersama tim Full-stack)

Komponen dibuat terpisah agar mudah dipindahkan ke repo web (TanStack Start + Tailwind + shadcn/ui):

```
src/
├── components/
│   ├── RelatedProducts.jsx   rekomendasi untuk halaman detail produk katalog
│   └── ui.jsx                kartu, KPI, loading, pesan error, select, badge
├── pages/
│   ├── OverviewPage.jsx      menu Ringkasan
│   ├── RecommendationPage.jsx
│   └── CancelRiskPage.jsx
└── lib/
    ├── data.js               alamat data (VITE_DATA_URL)
    ├── useJson.js            memuat JSON dengan status loading / error
    └── format.js             format angka, persen, rupiah
```

Langkah integrasi:

1. Salin folder `src/components`, `src/pages`, dan `src/lib` ke repo web, misalnya ke `src/features/admin-dashboard/`.
2. Salin `public/data/*.json` ke folder `public/data/` repo web.
3. Pasang `recharts` di repo web (`pnpm add recharts`). Tailwind sudah dipakai di repo web.
4. Buat route `/admin/dashboard` yang menampilkan ketiga halaman (bisa menyalin isi `App.jsx`).
5. Di halaman detail produk katalog, tampilkan rekomendasi:

   ```jsx
   <RelatedProducts productId={product.id} data={recommendations} limit={5} />
   ```

   `product.id` adalah ID integer produk (nomor urut list produk UMKM), sesuai kontrak di `docs/API_CONTRACT_DS_usulan.md`.

6. Jika nanti data disajikan dari backend, cukup ubah `VITE_DATA_URL` di `.env`, misalnya `VITE_DATA_URL=https://api.contoh.com/api/v1/ds`. Komponen tidak perlu diubah selama format JSON-nya sama.

Warna tema didefinisikan di `src/index.css` (blok `@theme`). Jika repo web memakai variabel warna shadcn sendiri, kelas seperti `bg-series-1` dan `text-ink-2` dapat diganti ke kelas tema web.
