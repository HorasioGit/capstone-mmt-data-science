# Usulan Tambahan API Contract — Bagian Data Science

Usulan untuk melengkapi bagian 7 (Product Recommendation) dan menambah bagian baru untuk dashboard analitik admin. Format mengikuti standar dokumen utama: JSON, `snake_case`, response `{ success, message, data }`.

**Penanggung jawab:** Horasio (Data Science)
**Status:** Usulan, menunggu kesepakatan tim

---

## Catatan ID Produk

- `products.id` memakai **nomor urut dari list produk UMKM** (kolom `No.`, 1–80). No. 77 (SULLAIR LS10) duplikat dari No. 76, jadi tidak dipakai.
- `services.id` memakai 1–6 sesuai daftar jasa di `items.csv` (kolom `api_id`).
- Dengan begitu hasil rekomendasi, review, dan semantic search merujuk ke ID yang sama.
- Data awal produk dan jasa bisa diambil dari `Dataset/data/items.csv` (kolom `api_id`, `nama`, `kategori_layanan`, `subkategori`, `deskripsi`, `harga_estimasi`, `merek_kompatibel`).

---

## 7. Product Recommendation API (melengkapi)

Rekomendasi dihitung offline oleh tim Data Science (model hybrid: produk yang sering dipesan bersama + kemiripan kategori, merek, dan deskripsi, dengan filter agar part dari merek yang tidak cocok tidak ditampilkan). Hasilnya diserahkan sebagai tabel, lalu disajikan backend.

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/products/:id/recommendations?limit=5` | Rekomendasi produk dan jasa terkait untuk halaman detail produk |

Query parameter:

| Parameter | Tipe | Default | Keterangan |
|---|---|---|---|
| limit | int | 5 | Jumlah rekomendasi, maksimal 10 |

Contoh response:

```json
{
  "success": true,
  "message": "Recommendations retrieved successfully",
  "data": {
    "product_id": 14,
    "recommendations": [
      {
        "rank": 1,
        "item_type": "product",
        "id": 57,
        "name": "KAESER AIR FILTER",
        "category": "Pengadaan Spareparts",
        "score": 0.82,
        "reason": "Sering dipesan bersama"
      },
      {
        "rank": 2,
        "item_type": "service",
        "id": 2,
        "name": "JASA SERVIS BERKALA KOMPRESOR",
        "category": "Pemeliharaan & Perbaikan",
        "score": 0.74,
        "reason": "Sering dipesan bersama"
      }
    ]
  }
}
```

Keterangan field:

- `item_type`: `product` (link ke `/products/:id`) atau `service` (link ke halaman layanan).
- `score`: 0–1, makin tinggi makin relevan. Untuk urutan saja, tidak perlu ditampilkan.
- `reason`: salah satu dari `Sering dipesan bersama`, `Layanan terkait`, `Merek kompatibel sama`, `Produk serupa`, `Produk terkait`. Boleh ditampilkan sebagai label kecil di kartu produk.

Error:

- `404` jika produk tidak ditemukan.
- Jika produk ada tetapi belum punya rekomendasi: `200` dengan `recommendations: []`. Frontend menyembunyikan section rekomendasi.

### Tabel yang diserahkan DS ke backend

`product_recommendations.csv`, bisa langsung di-import ke Supabase:

| Kolom | Tipe | Keterangan |
|---|---|---|
| product_id | int | Produk yang sedang dibuka |
| rank | int | 1 = paling relevan |
| item_type | text | `product` / `service` |
| recommended_id | int | ID produk/jasa yang direkomendasikan |
| score | float | 0–1 |
| reason | text | Alasan singkat |

Query backend cukup: `WHERE product_id = :id ORDER BY rank LIMIT :limit`, lalu join ke tabel produk/jasa untuk `name` dan `category`.

---

## 13. Dashboard Analitik Admin (baru)

Dashboard **read-only** untuk melihat ringkasan permintaan pelanggan dan rekomendasi. Bukan CMS: tidak ada fitur tambah/ubah produk. Data berasal dari data dummy/sintetis untuk demonstrasi.

Halaman: `/admin/dashboard` (dikerjakan DS, digabung ke repo web).

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/analytics/dashboard` | Seluruh data dashboard dalam satu response |

Query parameter opsional: `start_date`, `end_date` (format `YYYY-MM-DD`), `category`.

Contoh response (dipotong):

```json
{
  "success": true,
  "message": "Dashboard data retrieved successfully",
  "data": {
    "is_synthetic": true,
    "period": { "start_date": "2025-01-01", "end_date": "2026-11-30" },
    "kpi": {
      "total_orders": 1485,
      "completed_orders": 1109,
      "conversion_rate": 0.747,
      "total_value": 19500000000,
      "median_response_hours": 2.4
    },
    "monthly_trend": [
      { "month": "2025-01", "orders": 57, "completed": 44, "value": 610000000 }
    ],
    "category_share": [
      { "category": "Pengadaan Spareparts", "orders": 520 }
    ],
    "top_items": [
      { "item_type": "product", "id": 80, "name": "TANABE OIL FILTER", "orders": 480 }
    ],
    "response_vs_cancel": [
      { "bucket": "< 1 jam", "orders": 300, "cancel_rate": 0.18 }
    ],
    "frequently_bought_together": [
      { "item_a": "OLI KAESER", "item_b": "KAESER AIR FILTER", "orders_together": 40, "lift": 3.1 }
    ]
  }
}
```

Angka di atas hanya contoh format.

### Cara penyajian

Data dashboard dihitung offline oleh DS menjadi `dashboard.json`. Ada dua opsi, dipilih bersama:

1. **Backend** menyimpan `dashboard.json` dan mengembalikannya lewat endpoint di atas (sesuai ketentuan integrasi no. 3).
2. **Sementara/fallback:** file disimpan di frontend (`public/dashboard.json`) dan dibaca langsung, tanpa endpoint.

Filter tanggal dan kategori di opsi 2 dilakukan di sisi frontend.

---

## Ringkasan yang perlu disepakati

1. `products.id` = nomor urut list UMKM (1–80), `services.id` = 1–6.
2. Format response rekomendasi di bagian 7.
3. Backend menyediakan tabel `product_recommendations` dari CSV yang diserahkan DS.
4. Opsi penyajian dashboard (backend atau file statis).
5. Halaman `/admin/dashboard` dikerjakan DS di branch `feature/admin-dashboard`.
