# Data Science — Katalog Digital CV. Mitra Mulia Teknik

Capstone Asah 2026 (Dicoding × GoTo) · Tim **A26-CS121** · Bagian Data Science

| | Link |
|---|---|
| Dashboard admin (React, untuk web katalog) | https://capstone-asah-ds.vercel.app |
| Dashboard analisis data (Streamlit) | https://dashboard-mmt.streamlit.app |
| Repositori ini | https://github.com/HorasioGit/capstone-mmt-data-science.git |

> **Catatan data.** Nama, kategori, dan deskripsi produk berasal dari UMKM. Data pelanggan, armada mesin, pesanan, harga, dan ulasan adalah **data sintetis** buatan tim karena UMKM belum memiliki catatan digital. Semua angka hasil analisis dan model di repositori ini adalah ilustrasi metode, **bukan** kondisi bisnis CV. Mitra Mulia Teknik.

---

## 1. Masalah dan Peran Data

CV. Mitra Mulia Teknik (Surabaya) menjual unit kompresor, filter, oli, dan sparepart, serta melayani servis kompresor untuk pelanggan industri. Semua pertanyaan pelanggan masuk lewat WhatsApp dan dijawab manual oleh teknisi yang juga bekerja di lapangan, sehingga balasan sering lambat dan pertanyaan yang sama dijawab berulang kali.

Tim membangun katalog digital berbasis web. Peran Data Science di dalam solusi ini:

1. **Rekomendasi produk** di halaman detail katalog, agar pelanggan langsung melihat produk dan jasa pelengkap tanpa harus bertanya.
2. **Analisis data** pola permintaan pelanggan untuk pemilik usaha.
3. **Prediksi risiko pesanan batal** untuk menunjukkan seberapa cepat inquiry perlu dibalas.
4. **Dua dashboard**: dashboard admin yang digabung ke web katalog, dan dashboard Streamlit untuk analisis.

## 2. Struktur Repositori

```
├── Dataset/
│   ├── raw/                      data asli dari UMKM & dataset review tim AI
│   ├── data/                     data siap pakai (CSV)
│   ├── generate_dummy_data.py    pembuat data sintetis
│   ├── validate_data.py          29 pemeriksaan kualitas data
│   └── README_DATA.md            kamus data, cara pembuatan, keterbatasan
├── 01_eda.ipynb                  data wrangling, analisis, temuan
├── 02_rekomendasi.ipynb          model rekomendasi produk
├── 03_prediksi_batal.ipynb       model prediksi risiko batal
├── outputs/                      hasil model (dipakai dashboard & tim web)
├── streamlit_app/                dashboard analisis data (Streamlit)
├── admin-dashboard/              dashboard admin (React + Vite + Tailwind + Recharts)
├── docs/API_CONTRACT_DS_usulan.md  format data untuk tim Full-stack
└── requirements.txt
```

Urutan membaca notebook: `01_eda` → `02_rekomendasi` → `03_prediksi_batal`.

## 3. Data

### 3.1 Sumber

| Data | Sumber | Keterangan |
|---|---|---|
| 80 produk (nama, kategori, deskripsi) | **Data primer UMKM** | `Dataset/raw/List_Produk_MMT_-_Dengan_Deskripsi.xlsx` |
| 500 ulasan berlabel sentimen | **Sintetis**, dibuat oleh Pandu untuk fitur analisis sentimen | Disambungkan ke ID produk di `Dataset/data/reviews.csv` agar sama dengan katalog. **Tidak dipakai** di analisis dan model DS di repositori ini |
| 6 jenis jasa servis | Asumsi tim dari alur servis hasil wawancara | Ditandai `perlu_konfirmasi_umkm` |
| Harga, pelanggan, mesin, pesanan | **Sintetis** (`generate_dummy_data.py`, seed 2026) | Periode Jan 2025 – Nov 2026 |

### 3.2 Isi dataset (`Dataset/data/`)

| File | Baris | Isi |
|---|---|---|
| `items.csv` | 85 | 79 produk + 6 jasa, sudah dirapikan |
| `customers.csv` | 130 | Pelanggan anonim: sektor, kota, skala usaha |
| `machines.csv` | 212 | Kompresor milik pelanggan: merek, model, tipe |
| `orders.csv` | 1.485 | Pesanan/inquiry: waktu, kanal, jenis, waktu respon, status |
| `order_items.csv` | 4.290 | Item di tiap pesanan |
| `reviews.csv` | 500 | Ulasan sintetis buatan Pandu, ditambah `product_id` |

Kamus data lengkap ada di [`Dataset/README_DATA.md`](Dataset/README_DATA.md).

### 3.3 Cara pembuatan data sintetis

Data pesanan dibuat oleh `Dataset/generate_dummy_data.py`. Generator tidak mengacak angka secara bebas, tetapi menyimulasikan cara kerja bengkel kompresor berdasarkan alur bisnis dari wawancara, supaya data menyerupai karakteristik data asli. Prosesnya berjalan dalam empat tahap.

**Tahap 1: Katalog (`items.csv`).** List produk UMKM dirapikan (lihat 3.4), ditambah 6 jasa servis, lalu setiap item diberi harga estimasi per subkategori. Harga unit kompresor dihitung dari perkiraan daya (kW) yang diambil dari kode model, misalnya GA11 → 11 kW.

**Tahap 2: Pelanggan dan mesin (`customers.csv`, `machines.csv`).** Dibuat 130 pelanggan anonim dengan sektor industri, kota (mayoritas Surabaya, Sidoarjo, Gresik), dan skala usaha (kecil 45%, menengah 35%, besar 20%). Setiap pelanggan memiliki 1–5 kompresor. Merek mesin dipilih berdasarkan bobot popularitas (Atlas Copco dan Kaeser paling umum). Sekitar 60% pelanggan sudah ada sebelum 2025, sisanya bergabung bertahap, sehingga ada pelanggan baru dari waktu ke waktu.

**Tahap 3: Pesanan (`orders.csv`, `order_items.csv`).** Setiap pesanan dibuat dari salah satu skenario berikut. Isi pesanan menyesuaikan merek mesin pelanggan.

| Skenario | Isi pesanan |
|---|---|
| Servis berkala | Jasa servis + oli + oil filter, kadang air filter, separator, prefilter |
| Perbaikan | Keluhan (overheat, bocor oli, tekanan tidak stabil, error controller, kondensat, mesin mati) → tingkat kerusakan (ringan/sedang di lokasi, berat ke bengkel) → jasa perbaikan + part yang sesuai keluhan |
| Beli part | 1–3 consumable; oli biasanya dibeli bersama oil filter |
| Beli unit | Unit kompresor + jasa instalasi, kadang prefilter, auto drain, oli |
| Diagnosis | Jasa pengecekan saja |

Pelanggan kontrak servis datang ulang secara terjadwal (skala besar ±3 bulan, menengah ±4 bulan, kecil ±6 bulan). Pesanan lain muncul acak dengan rata-rata ±52 per bulan, dikalikan faktor tren dan musim: naik ±14% per tahun, turun saat Ramadan, naik menjelang akhir tahun. Keluhan overheat diperbanyak pada musim kemarau (Juli–Oktober).

**Tahap 4: Waktu respon dan status.** Waktu respon bergantung pada jam masuk pesanan. Pada jam kerja, pesan biasanya dibalas sekitar 1 jam, atau sekitar 5 jam bila teknisi sedang di lapangan (peluang 45%). Pesanan di luar jam kerja baru dibalas keesokan pagi. Peluang batal dihitung dengan

$$P(\text{batal}) = \frac{1}{1 + e^{-(\beta_{\text{skenario}} + 0{,}09 \cdot \min(\text{respon}, 30))}}$$

dengan $\beta$ berbeda per skenario (pembelian unit paling mudah batal, servis berkala paling jarang). Alasan batal dipilih acak, dan "respon lambat" makin sering muncul bila waktu respon makin lama. Harga transaksi diberi variasi ±8% dari harga estimasi untuk meniru negosiasi.

Generator memakai **seed tetap (2026)**, jadi menjalankannya ulang selalu menghasilkan data yang sama persis:

```bash
cd Dataset
python generate_dummy_data.py --input raw/List_Produk_MMT_-_Dengan_Deskripsi.xlsx --out data
python validate_data.py --data data
```

Karena pola di atas ditanam oleh generator, hasil analisis dan model akan menemukan kembali pola tersebut. Angka-angka di repositori ini dipakai untuk menunjukkan metode, bukan sebagai temuan tentang pelanggan asli.

### 3.4 Pembersihan data produk dari UMKM

| Masalah | Penanganan |
|---|---|
| 54 dari 80 produk (68%) berkategori LAIN-LAIN | Dipecah menjadi Unit Kompresor, Sparepart Merek, Separator, Oil Filter, Air Filter |
| Duplikat SULLAIR LS10 (No. 76 & 77) | Baris kedua dihapus |
| Merek hanya ada di nama | Diekstrak ke kolom `merek` dan `merek_kompatibel` |
| Tidak ada jasa dan harga | Ditambah 6 jasa dan harga estimasi (asumsi) |

Pemeriksaan kualitas (kunci unik, relasi antar tabel, nilai wajar, konsistensi status, kecocokan merek) dijalankan dengan `python Dataset/validate_data.py --data Dataset/data` dan lolos 29/29 cek.

### 3.5 Keterbatasan data

1. Pola pesanan ditanam oleh generator, sehingga model "menemukan kembali" pola tersebut.
2. 44 entri produk ("merek + kode model" dan "nama merek saja") ditafsirkan sebagai unit kompresor dan sparepart merek, masih perlu dikonfirmasi UMKM.
3. Harga dan jasa adalah asumsi tim.

## 4. Analisis Data (`01_eda.ipynb`)

### 4.1 Pertanyaan bisnis

| No | Pertanyaan |
|---|---|
| P1 | Bagaimana tren jumlah dan nilai pesanan per bulan? |
| P2 | Produk dan jasa apa yang paling banyak diminta? |
| P3 | Siapa pelanggan utama, dan seberapa besar peran pelanggan ulang? |
| P4 | Apakah waktu respon berpengaruh pada pesanan batal? |
| P5 | Keluhan mesin apa yang paling sering, dan adakah pola musiman? |
| P6 | Item apa yang sering dipesan bersama? |
| P7 | Berapa interval servis berkala pelanggan kontrak? |

### 4.2 Temuan utama

- **Respon lambat paling berkaitan dengan pembatalan.** Tingkat batal sekitar 14% bila dibalas ≤ 3 jam, dan sekitar 47% bila lebih dari 12 jam. Sebanyak 27% pesanan masuk di luar jam kerja, dengan median balasan 14 jam.
- **Permintaan dikuasai consumable dan jasa.** 10 item teratas (filter, oli, jasa servis/diagnosis) mencakup 64% kemunculan item di pesanan.
- **Pelanggan ulang** menyumbang 94% nilai pesanan selesai.
- **Musiman:** pesanan turun saat Ramadan dan naik menjelang akhir tahun; keluhan overheat lebih sering di musim kemarau (31% vs 25%).
- **Market basket:** pasangan terkuat Oli Atlas Copco Ndurance + Atlas Copco Oil Filter (lift 13,6).

### 4.3 Rekomendasi untuk UMKM

1. Balas inquiry dalam 3 jam; pasang balasan otomatis WhatsApp di luar jam kerja yang mengarahkan ke katalog.
2. Lengkapi foto, deskripsi, dan informasi kecocokan untuk filter, oli, dan jasa servis karena paling sering dicari.
3. Kirim pengingat servis berkala sesuai interval pelanggan (sekitar 3, 4, dan 6 bulan untuk skala besar, menengah, kecil).
4. Tambah stok thermostat dan oli menjelang musim kemarau.

## 5. Model Rekomendasi Produk (`02_rekomendasi.ipynb`)

### 5.1 Tugas dan evaluasi

Saat pelanggan membuka halaman produk $a$, sistem menampilkan $K = 5$ produk/jasa terkait. Data dibagi **berdasarkan waktu** agar tidak bocor: latih Jan 2025 – Mei 2026, validasi Jun – Agu 2026 (untuk tuning), uji Sep – Nov 2026. Untuk setiap pesanan uji berisi ≥ 2 item, setiap produk di pesanan itu dianggap halaman yang dibuka, dan item lain di pesanan yang sama menjadi item relevan $R_a$:

$$\text{Precision@}K = \frac{|L_a \cap R_a|}{K}, \qquad \text{Recall@}K = \frac{|L_a \cap R_a|}{|R_a|}, \qquad \text{Coverage} = \frac{|\bigcup_a L_a|}{\text{jumlah item}}$$

Metrik tambahan **salah merek**: persentase halaman yang menampilkan part dari merek yang tidak cocok.

### 5.2 Perbandingan model (data uji)

| Model | Precision@5 | Recall@5 | HitRate@5 | Coverage | Salah merek |
|---|---|---|---|---|---|
| Popularitas (baseline) | 0,237 | 0,445 | 0,716 | 0,071 | 0% |
| Co-occurrence (count) | 0,302 | 0,576 | 0,785 | 0,400 | 0% |
| Content-based (TF-IDF) | 0,048 | 0,091 | 0,229 | 0,894 | 65% |
| Hybrid α = 0,9 tanpa aturan merek | 0,304 | 0,582 | 0,790 | 0,741 | 18% |
| **Hybrid α = 0,9 + aturan merek (dipilih)** | **0,304** | **0,582** | **0,790** | **0,588** | **0%** |

Skor hybrid:

$$s(a,b) = \alpha \cdot \frac{s_{\text{cooc}}(a,b)}{\max_{b'} s_{\text{cooc}}(a,b')} + (1-\alpha)\cdot s_{\text{content}}(a,b)$$

### 5.3 Alasan pemilihan

Hybrid + aturan merek memiliki recall dan hit rate setara model terbaik, coverage jauh di atas baseline, tetap memberi rekomendasi untuk produk yang belum pernah dipesan (cold start), dan tidak pernah menampilkan part salah merek.

### 5.4 Peningkatan kinerja dan feature engineering

- **Tuning:** normalisasi co-occurrence (count, confidence, cosine) dan bobot $\alpha$ (0–1) disetel di data validasi; terpilih count dan $\alpha = 0{,}9$.
- **Aturan merek:** menurunkan rekomendasi salah merek dari 18% menjadi 0% tanpa mengurangi recall.
- **Backoff subkategori:** produk cold start meminjam pola produk sejenis, sehingga unit kompresor baru tetap direkomendasikan jasa instalasi dan prefilter.

Hasil: `outputs/product_recommendations.csv` (79 produk × 10 rekomendasi, dengan alasan).

## 6. Model Prediksi Risiko Batal (`03_prediksi_batal.ipynb`)

### 6.1 Tugas

Klasifikasi biner: apakah inquiry berakhir **batal (1)** atau **selesai (0)**. Fitur hanya memakai informasi yang diketahui saat inquiry masuk (jenis pesanan, nilai, jam, hari, profil pelanggan) ditambah waktu respon untuk simulasi. Data dibagi berdasarkan waktu dengan periode yang sama seperti model rekomendasi.

### 6.2 Keseimbangan kelas

Sekitar 25% pesanan batal (rasio ±1 : 3). Penanganan:

1. Metrik utama **F1-score kelas batal**, bukan akurasi.
2. `class_weight="balanced"` dengan bobot $w_c = n / (2 n_c)$, yaitu 0,67 (selesai) dan 2,0 (batal). Pada data validasi, F1 Logistic Regression naik dari 0,07 menjadi 0,35.
3. Threshold disetel di data validasi, dibatasi agar maksimal 40% inquiry ditandai berisiko.
4. Skor dikoreksi ke proporsi kelas asli agar bisa dibaca sebagai peluang (rata-rata prediksi 24,5% vs aktual 24,9%).

### 6.3 Perbandingan model (data uji)

| Model | F1 (batal) | Precision | Recall | ROC-AUC | PR-AUC |
|---|---|---|---|---|---|
| Dummy (kelas mayoritas) | 0,000 | 0,000 | 0,000 | 0,500 | 0,249 |
| Aturan: respon > 12 jam | 0,358 | 0,395 | 0,327 | 0,581 | 0,297 |
| Logistic Regression | 0,423 | 0,282 | 0,846 | 0,632 | 0,335 |
| Random Forest | 0,423 | 0,366 | 0,500 | 0,652 | 0,370 |
| **Gradient Boosting (dipilih)** | **0,476** | **0,374** | **0,654** | **0,660** | **0,385** |

Gradient Boosting dipilih karena F1 dan ROC-AUC tertinggi, dengan selisih ROC-AUC lebih dari 0,02 dibanding Logistic Regression.

### 6.4 Feature engineering dan tuning

| Kelompok fitur (validasi) | ROC-AUC GB | ROC-AUC LR |
|---|---|---|
| Dasar | 0,581 | 0,549 |
| + waktu masuk | 0,594 | 0,600 |
| + pelanggan | 0,586 | 0,580 |
| + riwayat pelanggan | 0,545 | 0,573 |
| + waktu respon | 0,618 | 0,619 |
| **Semua tanpa riwayat (dipakai)** | **0,644** | **0,627** |

Waktu respon adalah fitur paling berpengaruh. Fitur riwayat pelanggan justru menurunkan skor sehingga tidak dipakai. Hyperparameter (`C`; `max_depth`, `learning_rate`, `max_iter`) disetel dengan grid di data validasi.

### 6.5 Keterbatasan

ROC-AUC berada di kisaran menengah karena sebagian pembatalan memang acak (harga, stok, kebutuhan berubah). Model dilatih dengan data sintetis dan perlu dilatih ulang dengan data inquiry asli sebelum dipakai untuk keputusan nyata.

## 7. Dashboard

### 7.1 Dashboard admin — https://capstone-asah-ds.vercel.app

Untuk pemilik usaha, akan digabung ke web katalog sebagai halaman admin (read-only, bukan CMS).

- **Ringkasan:** KPI, tren pesanan, item terlaris, tingkat batal per lama respon, filter periode dan kategori.
- **Rekomendasi produk:** produk dan jasa terkait seperti yang tampil di halaman detail katalog.
- **Risiko batal:** simulasi peluang batal (pengukur jarum + kurva) dan contoh daftar prioritas balasan.

Detail teknis dan panduan integrasi: [`admin-dashboard/README.md`](admin-dashboard/README.md).

### 7.2 Dashboard analisis — https://dashboard-mmt.streamlit.app

Untuk tim dan penilai. Tab Ringkasan, Produk & Jasa, Respon & Pembatalan, Servis, dan Data; filter periode, kategori, sektor, kota, skala usaha; **upload CSV** untuk memperbarui data (dengan validasi kolom). Detail: [`streamlit_app/README.md`](streamlit_app/README.md).

## 8. Menjalankan Proyek

```bash
pip install -r requirements.txt

# (opsional) membuat ulang dan memeriksa data
cd Dataset
python generate_dummy_data.py --input raw/List_Produk_MMT_-_Dengan_Deskripsi.xlsx --out data
python validate_data.py --data data
cd ..

# notebook: jalankan dari folder ini, urut 01 -> 02 -> 03
jupyter notebook

# dashboard Streamlit
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py

# dashboard admin
python admin-dashboard/prep.py      # perbarui JSON bila data/model berubah
cd admin-dashboard && npm install && npm run dev
```

## 9. Cara Tim Lain Memakai Hasil DS

| Untuk | File | Cara pakai |
|---|---|---|
| Full-stack (rekomendasi katalog) | `admin-dashboard/public/data/recommendations.json` + komponen `RelatedProducts.jsx` | `<RelatedProducts productId={product.id} data={recommendations} limit={5} />` di halaman detail produk |
| Full-stack (versi tabel) | `outputs/product_recommendations.csv` | Import ke Supabase, query `WHERE product_id = :id ORDER BY rank` |
| Full-stack (dashboard admin) | folder `admin-dashboard/src` | Salin ke repo web sebagai route `/admin/dashboard` |
| Backend (data produk) | `Dataset/data/items.csv` | `api_id` = ID produk (nomor urut list UMKM 1–80), jasa 1–6 |
| Analisis sentimen & semantic search | `Dataset/data/items.csv`, `reviews.csv` | ID produk sama dengan katalog dan rekomendasi |

Kesepakatan format data dan ID: [`docs/API_CONTRACT_DS_usulan.md`](docs/API_CONTRACT_DS_usulan.md).

## 10. Pengembangan Selanjutnya: Mengganti Data Sintetis dengan Data Asli

Semua notebook dan dashboard membaca dari `Dataset/data/`, sehingga data sintetis dapat diganti tanpa mengubah kode:

1. Website mencatat otomatis klik tombol WhatsApp dan halaman produk yang dibuka (tanpa data pribadi). Data ini cukup untuk rekomendasi ("sering ditanyakan bersama"), produk terpopuler, dan tren minat.
2. Simpan dalam format kolom yang sama dengan `orders.csv` dan `order_items.csv`, jalankan `validate_data.py`, lalu jalankan ulang notebook dan `prep.py`. Dashboard Streamlit juga menerima upload CSV.
3. Model risiko batal dan angka omzet baru dapat dipakai jika status akhir pesanan (jadi/batal) dan waktu respon ikut dicatat.

Rekomendasi tetap berfungsi sejak hari pertama karena bagian content-based tidak membutuhkan data pesanan.

## 11. Library

Python: pandas, numpy, scikit-learn, matplotlib, joblib, openpyxl, jupyter, streamlit, plotly.
JavaScript: React, Vite, Tailwind CSS, Recharts, @fontsource-variable/plus-jakarta-sans.

Tidak ada dataset publik atau API model eksternal yang dipakai di bagian Data Science.
