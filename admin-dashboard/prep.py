"""
prep.py — menyiapkan data JSON untuk dashboard admin (React).

Membaca data dari Dataset/data/ dan hasil model dari outputs/, lalu menulis tiga file ke
admin-dashboard/public/data/:
    dashboard.json        data ringkas order (untuk KPI, tren, filter)
    recommendations.json  katalog + rekomendasi per produk (dari 02_rekomendasi.ipynb)
    cancel_risk.json      tabel simulasi risiko batal + contoh prioritas (dari 03_prediksi_batal.ipynb)

Jalankan dari folder Capstone Project:
    python admin-dashboard/prep.py
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "Dataset" / "data"
OUTPUTS = ROOT / "outputs"
DEST = HERE / "public" / "data"
DEST.mkdir(parents=True, exist_ok=True)

TEST_START = pd.Timestamp("2026-09-01")  # sama dengan 03_prediksi_batal.ipynb


def write(name, obj):
    path = DEST / name
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    print(f"  {name:<22} {path.stat().st_size / 1024:6.1f} KB")


items = pd.read_csv(DATA / "items.csv")
customers = pd.read_csv(DATA / "customers.csv")
orders = pd.read_csv(DATA / "orders.csv", parse_dates=["tanggal_order"])
lines = pd.read_csv(DATA / "order_items.csv")

# ---------------------------------------------------------------------------
# 1. dashboard.json — order dalam bentuk ringkas, agregasi dilakukan di browser
# ---------------------------------------------------------------------------
li = lines.merge(items[["item_id", "kategori_layanan"]], on="item_id")
main_cat = li.groupby("order_id").kategori_layanan.agg(lambda s: s.value_counts().index[0])
o = orders.merge(customers[["customer_id", "sektor_industri", "skala_usaha"]], on="customer_id")
o["kategori"] = o.order_id.map(main_cat)
o["jam_kerja"] = (o.tanggal_order.dt.weekday < 6) & o.tanggal_order.dt.hour.between(8, 16)
order_index = {oid: i for i, oid in enumerate(o.order_id)}

CAT = sorted(o.kategori.unique())
STATUS = ["selesai", "batal", "proses"]
SEKTOR = sorted(o.sektor_industri.unique())

dashboard = {
    "is_synthetic": True,
    "generated_from": "Dataset/data (data sintetis)",
    "categories": CAT,
    "sectors": SEKTOR,
    "items": [{"id": r.item_id, "name": r.nama, "type": r.tipe} for r in items.itertuples()],
    # kolom: tanggal, idx kategori, idx status, nilai, waktu respon (jam), jam kerja (0/1), idx sektor
    "orders": [[r.tanggal_order.strftime("%Y-%m-%d"), CAT.index(r.kategori), STATUS.index(r.status),
                int(r.nilai_order), round(float(r.waktu_respon_jam), 1), int(r.jam_kerja),
                SEKTOR.index(r.sektor_industri)] for r in o.itertuples()],
    "orders_columns": ["date", "category", "status", "value", "response_hours", "working_hours", "sector"],
    "status_labels": STATUS,
    # baris item: [indeks order, indeks item]
    "lines": [[order_index[r.order_id], int(items.index[items.item_id == r.item_id][0])] for r in lines.itertuples()],
}

# ---------------------------------------------------------------------------
# 2. recommendations.json
# ---------------------------------------------------------------------------
recs = pd.read_csv(OUTPUTS / "product_recommendations.csv")
prod = items[items.tipe == "produk"]
srv = items[items.tipe == "jasa"]


def item_card(r):
    return {"id": int(r.api_id), "name": r.nama, "category": r.kategori_layanan, "subcategory": r.subkategori,
            "brand": r.merek_kompatibel, "description": r.deskripsi, "price_estimate": int(r.harga_estimasi)}


recommendations = {
    "is_synthetic_orders": True,
    "products": [item_card(r) for r in prod.sort_values("nama").itertuples()],
    "services": [item_card(r) for r in srv.itertuples()],
    "recommendations": {
        str(pid): [{"rank": int(r["rank"]), "item_type": r["item_type"], "id": int(r["recommended_id"]),
                    "score": round(float(r["score"]), 3), "reason": r["reason"]}
                   for _, r in g.sort_values("rank").iterrows()]
        for pid, g in recs.groupby("product_id")
    },
    "model_comparison": pd.read_csv(OUTPUTS / "model_comparison.csv").round(3).to_dict(orient="records"),
}

# ---------------------------------------------------------------------------
# 3. cancel_risk.json — model dijalankan di sini untuk semua kombinasi isian simulator
# ---------------------------------------------------------------------------
bundle = joblib.load(OUTPUTS / "model_risiko_batal.joblib")
pipe = bundle["pipeline"]
n1, n0 = bundle["prior_correction"]["n1"], bundle["prior_correction"]["n0"]


def to_prob(score):
    odds = score / (1 - score) * (n1 / n0)
    return odds / (1 + odds)


SCEN = ["perbaikan", "beli_part", "servis_berkala", "beli_unit", "diagnosis"]
SCEN_LABEL = {"perbaikan": "Perbaikan", "beli_part": "Beli sparepart", "servis_berkala": "Servis berkala",
              "beli_unit": "Beli unit kompresor", "diagnosis": "Pengecekan / diagnosis"}
DAY_TYPES = {"weekday": 2, "saturday": 5, "sunday": 6}          # hari perwakilan: Rabu, Sabtu, Minggu
HOURS = list(range(24))
RESP = [0.5, 1, 2, 3, 4, 6, 9, 12, 18, 24, 36]
sector_mode = o.sektor_industri.mode()[0]

rows, keys = [], []
for sk in SCEN:
    sub = o[o.skenario == sk]
    for dt, wd in DAY_TYPES.items():
        for h in HOURS:
            for r in RESP:
                rows.append({"jumlah_item": float(sub.jumlah_item.median()), "log_nilai": float(np.log10(sub.nilai_order.median())),
                             "skenario": sk, "kanal": "WhatsApp", "jam": h,
                             "jam_kerja": int(wd < 6 and 8 <= h <= 16), "hari": wd, "bulan": 10,
                             "kontrak_servis_berkala": 0, "skala_usaha": "menengah", "sektor_industri": sector_mode,
                             "waktu_respon_jam": r, "order_sebelumnya": 0,
                             "rasio_batal_sebelumnya": bundle["p_bar"], "hari_sejak_order_terakhir": 365})
                keys.append((sk, dt, h))
probs = to_prob(pipe.predict_proba(pd.DataFrame(rows))[:, 1])
grid = {}
for (sk, dt, h), i in zip(keys, range(0, len(keys))):
    grid.setdefault(sk, {}).setdefault(dt, {}).setdefault(str(h), []).append(round(float(probs[i]), 3))

# contoh daftar prioritas: inquiry di data uji, diurutkan dari risiko tertinggi
test = o[(o.tanggal_order >= TEST_START) & (o.status != "proses")].copy()
test = test.merge(customers[["customer_id", "kota", "kontrak_servis_berkala"]], on="customer_id")
test["jam"] = test.tanggal_order.dt.hour
test["hari"] = test.tanggal_order.dt.weekday
test["bulan"] = test.tanggal_order.dt.month
test["log_nilai"] = np.log10(test.nilai_order)
test["kontrak_servis_berkala"] = test.kontrak_servis_berkala.astype(int)
test["jam_kerja"] = test.jam_kerja.astype(int)
test["order_sebelumnya"] = 0
test["rasio_batal_sebelumnya"] = bundle["p_bar"]
test["hari_sejak_order_terakhir"] = 365
test["risk"] = to_prob(pipe.predict_proba(test)[:, 1])
top = test.sort_values("risk", ascending=False).head(15)

cancel = {
    "is_synthetic": True,
    "model": "Gradient Boosting (03_prediksi_batal.ipynb)",
    "threshold": round(float(bundle["threshold_probability"]), 3),
    "scenarios": [{"key": k, "label": SCEN_LABEL[k]} for k in SCEN],
    "response_hours": RESP,
    "grid": grid,  # grid[skenario][jenis_hari][jam_masuk] = peluang batal untuk tiap nilai response_hours
    "priority_examples": [
        {"order_id": r.order_id, "date": r.tanggal_order.strftime("%Y-%m-%d %H:%M"),
         "scenario": SCEN_LABEL[r.skenario], "sector": r.sektor_industri, "city": r.kota,
         "response_hours": round(float(r.waktu_respon_jam), 1), "risk": round(float(r.risk), 3), "status": r.status}
        for r in top.itertuples()],
    "model_comparison": pd.read_csv(OUTPUTS / "cancel_model_comparison.csv").round(3).to_dict(orient="records"),
}

print("Menulis ke", DEST)
write("dashboard.json", dashboard)
write("recommendations.json", recommendations)
write("cancel_risk.json", cancel)
