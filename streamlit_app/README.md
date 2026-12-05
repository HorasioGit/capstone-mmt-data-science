# Dashboard Streamlit — Analisis Data MMT

Dashboard interaktif untuk analisis data (EDA) permintaan pelanggan CV. Mitra Mulia Teknik (data sintetis). Hasil model (rekomendasi produk dan simulasi risiko batal) ditampilkan di dashboard admin web, folder `admin-dashboard/`.

## Menjalankan di laptop

Dari folder `Capstone Project/`:

```
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/app.py
```

Dashboard membaca data langsung dari `Dataset/data/`.

## Isi dashboard

| Tab | Isi |
|---|---|
| Ringkasan | KPI (total order, % selesai, nilai order, median respon, pelanggan aktif), tren bulanan, order per kategori |
| Produk & Jasa | Item paling sering dipesan, item yang sering dipesan bersama (lift) |
| Respon & Pembatalan | Tingkat batal per lama respon, jam masuk pesanan, alasan batal |
| Servis | Keluhan perbaikan dan tingkat kerusakan, pola musiman overheat |
| Data | Tabel data sesuai filter, unduh CSV, format upload |

Filter di sidebar: periode, kategori layanan, sektor industri, kota, skala usaha.

**Pembaruan data:** di sidebar, bagian *Perbarui data (upload CSV)*, upload `orders.csv` dan `order_items.csv` dengan kolom yang sama seperti data bawaan. File divalidasi dulu; jika ada kolom yang kurang atau data tidak konsisten, dashboard menampilkan pesan dan tetap memakai data bawaan.

## Deploy ke Streamlit Community Cloud

1. Push folder `Capstone Project` ke GitHub (termasuk `Dataset/data/`).
2. Buka share.streamlit.io, pilih repo, isi *Main file path* dengan `streamlit_app/app.py`.
3. Streamlit Cloud otomatis memasang library dari `streamlit_app/requirements.txt`.

