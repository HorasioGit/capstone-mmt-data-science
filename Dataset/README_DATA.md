# Dataset Katalog Digital CV. Mitra Mulia Teknik (A26-CS121)

> **LABEL: DATA SINTETIS UNTUK DEMONSTRASI.** Hanya nama, kategori, dan deskripsi produk yang berasal dari UMKM. Semua data pelanggan, armada mesin, pesanan, harga, dan jasa servis adalah data dummy buatan tim. Hasil analisis dari data ini **tidak menggambarkan kondisi bisnis UMKM yang sebenarnya**.

## 1. Sumber dan cara pembuatan

| Komponen | Sumber |
|---|---|
| Nama, kategori asli, deskripsi 80 produk | Data primer dari UMKM (`List Produk MMT - Dengan Deskripsi.xlsx`) |
| Subkategori, merek, merek kompatibel, estimasi kapasitas | Turunan dari nama produk (aturan teks di `build_items`) |
| 6 item jasa servis | Asumsi tim, disusun dari alur layanan servis hasil wawancara (diagnosis on-site, perbaikan ringan/sedang di lokasi, kerusakan berat ke bengkel, testing & commissioning) |
| Harga estimasi | Asumsi tim (kisaran per subkategori), belum divalidasi UMKM |
| Pelanggan, mesin, pesanan | Simulasi berbasis skenario (`generate_dummy_data.py`, seed 2026) |

Data pesanan diposisikan sebagai **log permintaan/inquiry yang masuk lewat WhatsApp, telepon, atau datang langsung**, bukan data penjualan atau keuangan internal UMKM (yang berada di luar scope). Struktur yang sama nantinya bisa diisi dari klik tombol WhatsApp di katalog.

Reproduksi:

```
python generate_dummy_data.py --input "List_Produk_MMT.xlsx" --out data
python validate_data.py --data data
```

## 2. Pola bisnis yang sengaja ditanam

Pola ini dibuat agar analisis dan rekomendasi punya sinyal yang masuk akal. Saat presentasi, sampaikan bahwa pola ini adalah **asumsi simulasi**, bukan temuan dari data riil.

1. **Kecocokan merek.** Tiap pelanggan punya armada kompresor (1–5 mesin). Part bermerek (misalnya Oli Kaeser, Thermostat Atlas Copco) hanya dipesan untuk mesin merek yang sama; selain itu dipakai part umum/aftermarket. Controller MAM hanya untuk merek ekonomis; Piston Air Filter Set hanya untuk kompresor piston; ION 100HP Separator hanya untuk mesin ≥ 75 kW.
2. **Skenario pesanan.** Servis berkala (jasa + oli + oil filter + air filter/separator), perbaikan (keluhan → jasa sesuai tingkat kerusakan → part terkait keluhan), beli part saja, beli unit (unit + instalasi + prefilter/auto drain), dan diagnosis saja.
3. **Servis berkala terjadwal.** Pelanggan kontrak servis datang ulang tiap ±3/4/6 bulan (skala besar/menengah/kecil).
4. **Musiman.** Order turun saat Ramadan/Lebaran (Mar–Apr 2025, Feb–Mar 2026), naik saat maintenance akhir tahun (Nov–Des). Keluhan overheat lebih sering di musim kemarau (Jul–Okt). Tren tumbuh ±14% per tahun.
5. **Respon lambat → batal.** Waktu respon dipengaruhi jam masuk pesanan (di luar jam kerja menunggu sampai pagi) dan kesibukan teknisi di lapangan. Peluang batal naik seiring waktu respon. Ini mencerminkan masalah utama dari wawancara.
6. **Long-tail & cold start.** Sebagian kecil item sangat laris (filter, oli, jasa), banyak item jarang dipesan, dan 8 item tidak pernah dipesan. Item ini sengaja dibiarkan untuk menguji fallback content-based pada sistem rekomendasi.

## 3. Kamus data

### items.csv (85 baris: 79 produk + 6 jasa)

| Kolom | Tipe | Keterangan |
|---|---|---|
| item_id | string | `PRD-xxx` (xxx = No. asli di list UMKM) atau `SRV-xxx` untuk jasa. ID internal tim DS |
| api_id | int | ID integer untuk API web: produk = No. asli UMKM (`/products/:id`), jasa = 1–6 (`/services/:id`) |
| no_asli | int | Nomor baris di file UMKM (kosong untuk jasa) |
| nama | string | Nama produk/jasa |
| tipe | string | `produk` / `jasa` |
| kategori_asli | string | Kategori dari file UMKM |
| subkategori | string | Kategori hasil perapian (LAIN-LAIN dipecah jadi UNIT KOMPRESOR, SPAREPART MEREK, SEPARATOR, OIL FILTER, AIR FILTER) |
| kategori_layanan | string | Penjualan Unit / Pengadaan Spareparts / Pemeliharaan & Perbaikan (sama dengan dataset review) |
| kelompok | string | Kelompok besar: Unit Kompresor, Oli & Fluida, Filtrasi, Kontrol & Sensor, Sparepart Mekanis, Jasa Servis |
| merek | string | Merek pada nama produk; `UMUM` jika tidak ada |
| merek_kompatibel | string | Merek mesin yang cocok; `UMUM` = lintas merek (dengan catatan khusus di dalam kurung) |
| kapasitas_kw_estimasi | float | Estimasi daya unit dari angka pada kode model (khusus unit, **asumsi**) |
| harga_estimasi | int | Harga acuan dalam Rupiah (**dummy**) |
| deskripsi | string | Deskripsi dari UMKM / deskripsi jasa buatan tim |
| sumber | string | Asal data baris tersebut |
| perlu_konfirmasi_umkm | bool | True jika jenis barang/jasa masih asumsi dan perlu dikonfirmasi PIC |

### customers.csv (130 baris)

| Kolom | Tipe | Keterangan |
|---|---|---|
| customer_id | string | ID anonim `CUST-xxxx` (tanpa data pribadi) |
| sektor_industri | string | Sektor usaha pelanggan |
| kota | string | Kota/kabupaten pelanggan |
| skala_usaha | string | `kecil` / `menengah` / `besar` |
| jumlah_mesin | int | Jumlah kompresor yang dimiliki |
| kontrak_servis_berkala | bool | Pelanggan dengan jadwal servis rutin |
| aktif_sejak | date | Tanggal mulai menjadi pelanggan (bisa sebelum 2025) |
| pernah_order | bool | Pernah memesan pada periode data |

### machines.csv (armada kompresor pelanggan)

| Kolom | Tipe | Keterangan |
|---|---|---|
| machine_id | string | `MCH-xxxx` |
| customer_id | string | Pemilik mesin |
| merek | string | Merek kompresor |
| model_item_id | string | Model unit pada katalog (kosong jika model tidak ada di katalog) |
| kapasitas_kw_estimasi | float | Estimasi daya mesin |
| tipe_kompresor | string | `screw` / `piston` |

### orders.csv (1 baris = 1 pesanan/inquiry)

| Kolom | Tipe | Keterangan |
|---|---|---|
| order_id | string | `ORD-xxxxx`, urut berdasarkan waktu |
| customer_id | string | Pemesan |
| tanggal_order | datetime | Waktu pesanan masuk |
| kanal | string | WhatsApp / Telepon / Datang langsung |
| tipe_order | string | `jasa` / `produk` |
| skenario | string | servis_berkala, perbaikan, beli_part, beli_unit, diagnosis |
| machine_id | string | Mesin yang terkait pesanan |
| jenis_keluhan | string | Keluhan mesin (khusus perbaikan) |
| tingkat_kerusakan | string | ringan / sedang / berat (khusus perbaikan) |
| lokasi_pengerjaan | string | on-site / bengkel (khusus jasa & instalasi) |
| waktu_respon_jam | float | Lama sampai pesan pertama dibalas |
| status | string | selesai / batal / proses |
| alasan_batal | string | Terisi hanya jika status batal |
| nilai_order | int | Total Rupiah semua baris item (dihitung juga untuk order batal; untuk omzet pakai status selesai) |
| jumlah_item | int | Jumlah baris item |

### order_items.csv (1 baris = 1 item dalam pesanan)

| Kolom | Tipe | Keterangan |
|---|---|---|
| line_id | string | `LN-xxxxxx` |
| order_id | string | Pesanan induk |
| item_id | string | Item yang dipesan |
| qty | int | Jumlah |
| harga_satuan | int | Harga setelah negosiasi (±8% dari harga estimasi) |
| subtotal | int | qty × harga_satuan |

Relasi: `orders.customer_id → customers`, `orders.machine_id → machines`, `order_items.order_id → orders`, `order_items.item_id → items`, `machines.model_item_id → items`.

## 4. Keterbatasan

1. Harga, jasa, dan seluruh transaksi adalah asumsi; angka omzet tidak boleh diklaim sebagai kondisi UMKM.
2. 44 produk (32 entri "merek + kode model" dan 12 entri "nama merek saja") ditafsirkan sebagai unit kompresor dan sparepart merek. Tafsiran ini ditandai `perlu_konfirmasi_umkm = True`.
3. Satu duplikat di file UMKM (SULLAIR LS10, No. 76 dan 77) disatukan menjadi PRD-076.
4. Pola pada bagian 2 ditanam oleh generator, jadi hasil model rekomendasi dan analisis akan "menemukan kembali" pola tersebut. Evaluasi model tetap valid untuk membandingkan metode, tetapi bukan bukti perilaku pelanggan asli.
5. Kapasitas kW diambil dari angka di kode model dan bisa tidak sesuai spesifikasi pabrikan.

## 5. Tambahan: reviews.csv (dataset sentimen dari Pandu)

Dataset review 500 baris buatan Pandu (`Dataset_Sentimen_CV_Mitra_Mulia_Teknik_500_Review.xlsx`) disalin ke `data/reviews.csv` dengan tambahan kolom `item_id` dan `product_id` (= `api_id`), hasil pencocokan nama `produk_terkait` ke `items.nama` (500/500 cocok persis). Kolom lain tidak diubah: `id_review`, `kategori_layanan`, `produk_terkait`, `teks_review`, `sentimen` (Positif/Netral/Negatif). Kolom `items.kategori_layanan` memakai tiga kategori yang sama dengan dataset ini.

Review tidak punya tanggal, pelanggan, maupun rating, sehingga tidak terhubung ke `orders`. 12 entri "nama merek saja" dan 6 item jasa tidak punya review.
