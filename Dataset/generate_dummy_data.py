"""
Generator data dummy (SINTETIS) untuk capstone A26-CS121
Katalog Digital CV. Mitra Mulia Teknik

Input : List_Produk_MMT_-_Dengan_Deskripsi.xlsx (data primer dari UMKM)
Output: folder data/
    items.csv        master produk + jasa (produk dari UMKM, jasa & harga = asumsi tim)
    customers.csv    pelanggan anonim (sintetis)
    machines.csv     armada kompresor milik pelanggan (sintetis)
    orders.csv       log pesanan/inquiry (sintetis)
    order_items.csv  baris item per pesanan (sintetis)

Semua data selain nama/kategori/deskripsi produk adalah SINTETIS untuk demonstrasi.
Jalankan: python generate_dummy_data.py --input <path_xlsx> --out data
"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 2026
START = pd.Timestamp("2025-01-01")
END = pd.Timestamp("2026-11-30 23:59")

# ---------------------------------------------------------------------------
# 1. MASTER ITEM
# ---------------------------------------------------------------------------
BRANDS = [  # urutan penting: yang lebih panjang dulu
    "ATLAS COPCO", "GARDNER DENVER", "INGERSOLL RAND", "LUX AIR", "ANESTIWATA",
    "KAESER", "HITACHI", "SULLAIR", "ECOAIR", "AIRMAN", "ARCOMP", "BELLAIR",
    "BOREAS", "CECCATO", "CHAMPION", "COMPAIR", "DEHAHA", "EFT", "EKOMAK",
    "HYDROVANE", "ION", "JAGUAR", "JIEBAO", "KOBELCO", "KOINTEC", "LINGHEIN",
    "MEIJI", "NAKAHARA", "OSG", "PUMA", "QQF", "QUINCY", "SHARK", "SWAN",
    "TALVZG", "TANABE", "ECOOIL",
]
BRAND_CLEAN = {"ANESTIWATA": "ANEST IWATA"}
# merek aftermarket: produknya dipakai lintas merek kompresor
AFTERMARKET = {"ARCOMP", "ION", "NAKAHARA", "TALVZG", "TANABE", "ECOOIL"}
# merek kompresor "ekonomis" yang umumnya memakai controller generik MAM
CONTROLLER_MAM_BRANDS = {"JIEBAO", "LINGHEIN", "SHARK", "SWAN", "PUMA", "JAGUAR",
                         "DEHAHA", "BOREAS", "KOINTEC", "LUX AIR", "EFT", "OSG",
                         "MEIJI", "EKOMAK", "QQF", "CHAMPION", "BELLAIR"}
PISTON_BRANDS = {"PUMA", "JAGUAR", "LUX AIR", "SWAN", "MEIJI", "ANEST IWATA"}

# kisaran harga dummy per subkategori (Rupiah)
PRICE_RANGE = {
    "AUTO DRAIN": (650_000, 2_800_000),
    "CONTROLLER": (7_500_000, 22_000_000),
    "SPAREPART CONTROLLER": (900_000, 4_500_000),
    "MECH SEAL": (1_800_000, 6_500_000),
    "OLI": (1_600_000, 6_000_000),
    "PREFILTER AFTERFILTER": (900_000, 4_200_000),
    "PRESSURE SENSOR": (2_200_000, 6_000_000),
    "PRESSURE SWITCH": (450_000, 1_600_000),
    "THERMOSTAT": (1_100_000, 4_800_000),
    "SEPARATOR": (1_500_000, 8_500_000),
    "OIL FILTER": (350_000, 1_600_000),
    "AIR FILTER": (300_000, 2_000_000),
    "SPAREPART MEREK": (600_000, 5_500_000),
}


def extract_brand(name: str) -> str:
    for b in BRANDS:
        if re.search(rf"\b{re.escape(b)}\b", name):
            return BRAND_CLEAN.get(b, b)
    return "UMUM"


def subcategory(row) -> str:
    n, k = row["Nama"], row["Kategori"]
    if k == "CONTROLLER":
        return "SPAREPART CONTROLLER" if n.startswith("SPAREPART") else "CONTROLLER"
    if k != "LAIN-LAIN":
        return k
    if "SEPARATOR" in n:
        return "SEPARATOR"
    if "OIL FILTER" in n:
        return "OIL FILTER"
    if "AIR FILTER" in n or "SPAREPART FILTER" in n:
        return "AIR FILTER"
    brand = extract_brand(n)
    rest = n.replace(brand.replace(" ", ""), "").replace(brand, "").strip()
    if rest == "":
        return "SPAREPART MEREK"     # hanya nama merek -> asumsi: part umum utk merek tsb
    return "UNIT KOMPRESOR"          # merek + kode model -> asumsi: unit kompresor


GROUP = {
    "UNIT KOMPRESOR": "Unit Kompresor",
    "OLI": "Oli & Fluida",
    "OIL FILTER": "Filtrasi", "AIR FILTER": "Filtrasi", "SEPARATOR": "Filtrasi",
    "PREFILTER AFTERFILTER": "Filtrasi", "AUTO DRAIN": "Filtrasi",
    "CONTROLLER": "Kontrol & Sensor", "SPAREPART CONTROLLER": "Kontrol & Sensor",
    "PRESSURE SENSOR": "Kontrol & Sensor", "PRESSURE SWITCH": "Kontrol & Sensor",
    "THERMOSTAT": "Kontrol & Sensor",
    "MECH SEAL": "Sparepart Mekanis", "SPAREPART MEREK": "Sparepart Mekanis",
}

SERVICES = [
    # nama, subkategori, harga min, harga max, deskripsi
    ("JASA PENGECEKAN DAN DIAGNOSIS KOMPRESOR", "DIAGNOSIS", 500_000, 1_500_000,
     "Kunjungan teknisi ke lokasi pelanggan untuk pengecekan dan diagnosis awal kondisi mesin kompresor sebelum penawaran perbaikan."),
    ("JASA SERVIS BERKALA KOMPRESOR", "SERVIS BERKALA", 1_500_000, 4_000_000,
     "Perawatan rutin kompresor meliputi penggantian oli, filter, dan pengecekan komponen sesuai jam operasi mesin. Harga belum termasuk sparepart."),
    ("JASA PERBAIKAN KOMPRESOR RINGAN (ON-SITE)", "PERBAIKAN RINGAN", 2_000_000, 5_000_000,
     "Perbaikan kerusakan ringan dan penggantian komponen kecil langsung di lokasi pelanggan."),
    ("JASA PERBAIKAN KOMPRESOR SEDANG (ON-SITE)", "PERBAIKAN SEDANG", 5_000_000, 12_000_000,
     "Perbaikan kerusakan tingkat sedang dan penggantian beberapa komponen yang dikerjakan di lokasi pelanggan."),
    ("JASA OVERHAUL KOMPRESOR (BENGKEL)", "OVERHAUL", 25_000_000, 80_000_000,
     "Penanganan kerusakan berat; mesin diangkut ke bengkel untuk pembongkaran, perbaikan menyeluruh, serta testing dan commissioning."),
    ("JASA INSTALASI DAN COMMISSIONING UNIT", "INSTALASI", 3_000_000, 10_000_000,
     "Pemasangan unit kompresor baru beserta jalur udara, pengujian fungsi, dan commissioning di lokasi pelanggan."),
]


def estimate_kw(name: str):
    nums = [int(x) for x in re.findall(r"\d+", name)]
    if not nums:
        return np.nan
    n = nums[0]
    if n > 250:
        n = int(str(n)[:2])
    return float(n)


def build_items(xlsx: Path, rng) -> pd.DataFrame:
    raw = pd.read_excel(xlsx)
    raw["Nama"] = raw["Nama"].str.strip().str.upper()
    dup = raw["Nama"].duplicated(keep="first")
    raw = raw[~dup].copy()   # SULLAIR LS10 tercatat 2x (No. 76 & 77)

    raw["merek"] = raw["Nama"].map(extract_brand)
    raw["subkategori"] = raw.apply(subcategory, axis=1)
    raw["kelompok"] = raw["subkategori"].map(GROUP)
    raw["tipe"] = "produk"

    def compat(r):
        b, sub, n = r["merek"], r["subkategori"], r["Nama"]
        if sub == "UNIT KOMPRESOR":
            return b
        if b in ("UMUM",) or b in AFTERMARKET or b == "ECOOIL":
            if sub == "CONTROLLER":
                return "UMUM (merek ekonomis)"
            if "PISTON" in n:
                return "UMUM (kompresor piston)"
            if "ION 100HP" in n:
                return "UMUM (kompresor >= 75 kW)"
            return "UMUM"
        return b
    raw["merek_kompatibel"] = raw.apply(compat, axis=1)
    raw["kapasitas_kw_estimasi"] = np.where(
        raw["subkategori"] == "UNIT KOMPRESOR", raw["Nama"].map(estimate_kw), np.nan)

    def price(r):
        if r["subkategori"] == "UNIT KOMPRESOR":
            kw = r["kapasitas_kw_estimasi"] if not np.isnan(r["kapasitas_kw_estimasi"]) else 22
            p = 18_000_000 + kw * 4_300_000 * rng.uniform(0.85, 1.2)
        else:
            lo, hi = PRICE_RANGE[r["subkategori"]]
            p = rng.uniform(lo, hi)
            if r["merek"] in ("ATLAS COPCO", "KAESER", "SULLAIR", "INGERSOLL RAND", "HITACHI"):
                p *= 1.25  # part original merek premium lebih mahal
        return int(round(p, -4))
    raw["harga_estimasi"] = raw.apply(price, axis=1)

    raw["perlu_konfirmasi_umkm"] = raw["subkategori"].isin(["UNIT KOMPRESOR", "SPAREPART MEREK"])

    items = pd.DataFrame({
        "item_id": [f"PRD-{i:03d}" for i in raw["No."]],
        "no_asli": raw["No."],
        "nama": raw["Nama"],
        "tipe": raw["tipe"],
        "kategori_asli": raw["Kategori"],
        "subkategori": raw["subkategori"],
        "kelompok": raw["kelompok"],
        "merek": raw["merek"],
        "merek_kompatibel": raw["merek_kompatibel"],
        "kapasitas_kw_estimasi": raw["kapasitas_kw_estimasi"],
        "harga_estimasi": raw["harga_estimasi"],
        "deskripsi": raw["Deskripsi"],
        "sumber": "UMKM (nama, kategori, deskripsi); harga & atribut turunan = asumsi tim",
        "perlu_konfirmasi_umkm": raw["perlu_konfirmasi_umkm"],
    })

    srv = []
    for i, (nama, sub, lo, hi, desk) in enumerate(SERVICES, start=1):
        srv.append({
            "item_id": f"SRV-{i:03d}", "no_asli": np.nan, "nama": nama, "tipe": "jasa",
            "kategori_asli": np.nan, "subkategori": sub, "kelompok": "Jasa Servis",
            "merek": "UMUM", "merek_kompatibel": "UMUM", "kapasitas_kw_estimasi": np.nan,
            "harga_estimasi": int(round(rng.uniform(lo, hi), -4)), "deskripsi": desk,
            "sumber": "Asumsi tim berdasarkan alur layanan servis dari wawancara",
            "perlu_konfirmasi_umkm": True,
        })
    items = pd.concat([items, pd.DataFrame(srv)], ignore_index=True)
    # id integer sesuai API_CONTRACT: produk -> /products/:id (No. asli UMKM), jasa -> /services/:id
    items.insert(1, "api_id", np.where(items.tipe == "jasa",
                                       items.item_id.str[-3:].astype(int),
                                       items.no_asli.fillna(0).astype(int)))
    # kategori layanan diseragamkan dengan dataset review (Pandu)
    items.insert(7, "kategori_layanan", np.select(
        [items.tipe == "jasa", items.subkategori == "UNIT KOMPRESOR"],
        ["Pemeliharaan & Perbaikan", "Penjualan Unit"], "Pengadaan Spareparts"))
    return items


# ---------------------------------------------------------------------------
# 2. PELANGGAN & ARMADA KOMPRESOR
# ---------------------------------------------------------------------------
SECTORS = {
    "Tekstil & Garmen": 0.16, "Makanan & Minuman": 0.15, "Plastik & Kemasan": 0.12,
    "Logam & Fabrikasi": 0.12, "Otomotif & Bengkel": 0.10, "Kayu & Furnitur": 0.08,
    "Kimia & Farmasi": 0.08, "Percetakan": 0.07, "Konstruksi": 0.06, "Lainnya": 0.06,
}
CITIES = {
    "Surabaya": 0.38, "Sidoarjo": 0.20, "Gresik": 0.15, "Pasuruan": 0.08,
    "Mojokerto": 0.07, "Lamongan": 0.05, "Malang": 0.04, "Luar Jawa Timur": 0.03,
}
BRAND_POP = {  # popularitas merek di armada pelanggan
    "ATLAS COPCO": 10, "KAESER": 8, "HITACHI": 6, "SULLAIR": 4, "KOBELCO": 3,
    "JIEBAO": 5, "LINGHEIN": 4, "SHARK": 4, "SWAN": 4, "PUMA": 5, "JAGUAR": 3,
    "ECOAIR": 3, "AIRMAN": 3, "CECCATO": 2, "COMPAIR": 2, "GARDNER DENVER": 2,
    "QUINCY": 1, "HYDROVANE": 1, "BELLAIR": 1, "CHAMPION": 1, "DEHAHA": 1,
    "EFT": 1, "EKOMAK": 1, "MEIJI": 1, "OSG": 1, "BOREAS": 1, "KOINTEC": 1,
    "LUX AIR": 2, "QQF": 1, "ANEST IWATA": 2, "INGERSOLL RAND": 2,
}


def wchoice(rng, d):
    keys = list(d)
    p = np.array([d[k] for k in keys], dtype=float)
    return keys[rng.choice(len(keys), p=p / p.sum())]


def build_customers(items, rng, n=130):
    units = items[items.subkategori == "UNIT KOMPRESOR"]
    customers, machines = [], []
    span_days = (END - START).days
    mid = 1
    for i in range(1, n + 1):
        size = wchoice(rng, {"kecil": 0.45, "menengah": 0.35, "besar": 0.20})
        n_mach = {"kecil": 1, "menengah": int(rng.integers(1, 3)), "besar": int(rng.integers(3, 6))}[size]
        if rng.random() < 0.6:   # pelanggan lama (sudah ada sebelum periode data)
            aktif = START - pd.Timedelta(days=int(rng.integers(60, 1200)))
        else:
            aktif = START + pd.Timedelta(days=int(rng.integers(30, span_days - 20)))
        customers.append({
            "customer_id": f"CUST-{i:04d}",
            "sektor_industri": wchoice(rng, SECTORS),
            "kota": wchoice(rng, CITIES),
            "skala_usaha": size,
            "jumlah_mesin": n_mach,
            "kontrak_servis_berkala": bool(rng.random() < {"kecil": 0.15, "menengah": 0.35, "besar": 0.6}[size]),
            "aktif_sejak": aktif.normalize(),
        })
        main_brand = wchoice(rng, BRAND_POP)
        for _ in range(n_mach):
            b = main_brand if rng.random() < 0.7 else wchoice(rng, BRAND_POP)
            cand = units[units.merek == b]
            model = cand.sample(1, random_state=int(rng.integers(1e9))).iloc[0] if len(cand) else None
            machines.append({
                "machine_id": f"MCH-{mid:04d}", "customer_id": f"CUST-{i:04d}", "merek": b,
                "model_item_id": None if model is None else model.item_id,
                "kapasitas_kw_estimasi": (model.kapasitas_kw_estimasi if model is not None
                                          else float(rng.choice([7.5, 11, 15, 22, 37, 55]))),
                "tipe_kompresor": "piston" if b in PISTON_BRANDS and rng.random() < 0.6 else "screw",
            })
            mid += 1
    return pd.DataFrame(customers), pd.DataFrame(machines)


# ---------------------------------------------------------------------------
# 3. PESANAN
# ---------------------------------------------------------------------------
FAULTS = {  # keluhan: (bobot, distribusi tingkat kerusakan, subkategori part terkait)
    "Overheat / suhu tinggi": (0.24, {"ringan": .45, "sedang": .40, "berat": .15},
                               ["THERMOSTAT", "OLI", "OIL FILTER", "SEPARATOR"]),
    "Kebocoran oli": (0.16, {"ringan": .25, "sedang": .50, "berat": .25},
                      ["MECH SEAL", "OLI", "SEPARATOR"]),
    "Tekanan tidak stabil": (0.18, {"ringan": .50, "sedang": .40, "berat": .10},
                             ["PRESSURE SENSOR", "PRESSURE SWITCH", "SEPARATOR", "AIR FILTER"]),
    "Error pada controller": (0.14, {"ringan": .35, "sedang": .55, "berat": .10},
                              ["CONTROLLER", "SPAREPART CONTROLLER", "PRESSURE SENSOR"]),
    "Kondensat / air berlebih": (0.14, {"ringan": .70, "sedang": .28, "berat": .02},
                                 ["AUTO DRAIN", "PREFILTER AFTERFILTER"]),
    "Mesin mati total": (0.14, {"ringan": .05, "sedang": .35, "berat": .60},
                         ["MECH SEAL", "SPAREPART MEREK", "SPAREPART CONTROLLER", "THERMOSTAT", "OLI"]),
}
SEVERITY_SERVICE = {"ringan": "SRV-003", "sedang": "SRV-004", "berat": "SRV-005"}


class OrderGen:
    def __init__(self, items, customers, machines, rng):
        self.items, self.cust, self.mach, self.rng = items, customers, machines, rng
        self.prod = items[items.tipe == "produk"]
        self.price = items.set_index("item_id")["harga_estimasi"].to_dict()
        self.orders, self.lines = [], []
        self.oid = 1

    # --- pilih part yang cocok dengan merek & tipe mesin ---
    def pick_part(self, sub, machine, prefer_brand=0.75):
        cand = self.prod[self.prod.subkategori == sub]
        if sub == "SPAREPART MEREK":
            c = cand[cand.merek == machine.merek]
            return None if c.empty else c.iloc[0].item_id
        brand_c = cand[cand.merek_kompatibel == machine.merek]
        generic = cand[cand.merek_kompatibel.str.startswith("UMUM")]
        if sub == "CONTROLLER":
            generic = generic if machine.merek in CONTROLLER_MAM_BRANDS else generic.iloc[0:0]
        if sub == "AIR FILTER":
            piston = generic[generic.merek_kompatibel.str.contains("piston")]
            generic = piston if machine.tipe_kompresor == "piston" else generic.drop(piston.index)
        if sub == "SEPARATOR":
            big = generic[generic.merek_kompatibel.str.contains("75 kW")]
            generic = big if machine.kapasitas_kw_estimasi >= 75 else generic.drop(big.index)
        if not brand_c.empty and (self.rng.random() < prefer_brand or generic.empty):
            return brand_c.sample(1, random_state=int(self.rng.integers(1e9))).iloc[0].item_id
        if generic.empty:
            return None
        return generic.sample(1, random_state=int(self.rng.integers(1e9))).iloc[0].item_id

    def qty_for(self, sub):
        r = self.rng
        if sub in ("OLI",):
            return int(r.choice([1, 1, 2, 2, 3, 4]))
        if sub in ("OIL FILTER", "AIR FILTER", "PREFILTER AFTERFILTER"):
            return int(r.choice([1, 1, 1, 2, 2, 3]))
        if sub in ("AUTO DRAIN", "PRESSURE SWITCH"):
            return int(r.choice([1, 1, 1, 2]))
        return 1

    def add_line(self, oid, item_id, qty=None):
        if item_id is None:
            return
        sub = self.items.loc[self.items.item_id == item_id, "subkategori"].iat[0]
        qty = qty or self.qty_for(sub)
        # harga negosiasi +-8% dari harga estimasi
        hs = int(round(self.price[item_id] * self.rng.uniform(0.92, 1.08), -3))
        self.lines.append({"order_id": oid, "item_id": item_id, "qty": qty,
                           "harga_satuan": hs, "subtotal": hs * qty})

    # --- skenario pesanan ---
    def scenario_lines(self, scen, cust_id, ts):
        r = self.rng
        machines = self.mach[self.mach.customer_id == cust_id]
        m = machines.sample(1, random_state=int(r.integers(1e9))).iloc[0]
        meta = {"skenario": scen, "machine_id": m.machine_id, "jenis_keluhan": None,
                "tingkat_kerusakan": None, "lokasi_pengerjaan": None}
        items = []
        if scen == "servis_berkala":
            items.append("SRV-002")
            items.append(self.pick_part("OLI", m))
            items.append(self.pick_part("OIL FILTER", m))
            if r.random() < .6: items.append(self.pick_part("AIR FILTER", m))
            if r.random() < .3 and m.tipe_kompresor == "screw": items.append(self.pick_part("SEPARATOR", m))
            if r.random() < .25: items.append(self.pick_part("PREFILTER AFTERFILTER", m))
            meta["lokasi_pengerjaan"] = "on-site"
        elif scen == "perbaikan":
            w = {k: v[0] for k, v in FAULTS.items()}
            if ts.month in (7, 8, 9, 10):              # musim kemarau: overheat naik
                w["Overheat / suhu tinggi"] *= 1.6
            fault = wchoice(r, w)
            sev = wchoice(r, FAULTS[fault][1])
            meta.update(jenis_keluhan=fault, tingkat_kerusakan=sev,
                        lokasi_pengerjaan="bengkel" if sev == "berat" else "on-site")
            if r.random() < .65: items.append("SRV-001")
            items.append(SEVERITY_SERVICE[sev])
            parts = FAULTS[fault][2]
            k = {"ringan": 1, "sedang": 2, "berat": 3}[sev]
            chosen = list(r.choice(parts, size=min(k, len(parts)), replace=False))
            if parts[0] not in chosen: chosen[0] = parts[0]    # part utama hampir selalu ikut
            for sub in chosen:
                items.append(self.pick_part(sub, m))
        elif scen == "beli_part":
            pool = {"OIL FILTER": 5, "AIR FILTER": 4, "OLI": 5, "PREFILTER AFTERFILTER": 3,
                    "AUTO DRAIN": 3, "SEPARATOR": 2, "THERMOSTAT": 1.5, "PRESSURE SWITCH": 1.5,
                    "PRESSURE SENSOR": 1, "MECH SEAL": 1, "SPAREPART MEREK": 1.5,
                    "SPAREPART CONTROLLER": 1}
            n = int(r.choice([1, 1, 2, 2, 3]))
            subs = []   # list (bukan set) supaya urutan & hasil selalu sama
            while len(subs) < n:
                s_ = wchoice(r, pool)
                if s_ not in subs: subs.append(s_)
            # pasangan alami: oli hampir selalu dibeli dengan oil filter
            if "OLI" in subs and "OIL FILTER" not in subs and r.random() < .7: subs.append("OIL FILTER")
            if "PREFILTER AFTERFILTER" in subs and "AUTO DRAIN" not in subs and r.random() < .5: subs.append("AUTO DRAIN")
            for sub in subs:
                items.append(self.pick_part(sub, m))
        elif scen == "beli_unit":
            units = self.prod[self.prod.subkategori == "UNIT KOMPRESOR"]
            same = units[units.merek == m.merek]
            u = (same if (len(same) and r.random() < .6) else units).sample(
                1, random_state=int(r.integers(1e9))).iloc[0]
            items.append(u.item_id)
            if r.random() < .8: items.append("SRV-006")
            fake_m = m.copy(); fake_m["merek"] = u.merek
            if r.random() < .6: items.append(self.pick_part("PREFILTER AFTERFILTER", fake_m))
            if r.random() < .5: items.append(self.pick_part("AUTO DRAIN", fake_m))
            if r.random() < .3: items.append(self.pick_part("OLI", fake_m))
            meta["lokasi_pengerjaan"] = "on-site"
        elif scen == "diagnosis":
            items.append("SRV-001")
            meta["lokasi_pengerjaan"] = "on-site"
        items = [i for i in dict.fromkeys(items) if i is not None]
        return meta, items

    def response_hours(self, ts):
        r = self.rng
        jam_kerja = ts.weekday() < 6 and 8 <= ts.hour < 17
        if jam_kerja:
            busy = r.random() < 0.45          # teknisi sedang di lapangan
            h = r.lognormal(np.log(5.0 if busy else 1.0), 0.6)
        else:
            # di luar jam kerja: tunggu sampai jam 08:00 hari kerja berikutnya
            nxt = ts.normalize() + pd.Timedelta(hours=8)
            if ts.hour >= 8: nxt += pd.Timedelta(days=1)
            while nxt.weekday() == 6: nxt += pd.Timedelta(days=1)
            h = (nxt - ts).total_seconds() / 3600 + r.lognormal(np.log(1.5), 0.6)
        return round(float(h), 2)

    def status_for(self, scen, resp_h, ts, n_items):
        r = self.rng
        if ts > END - pd.Timedelta(days=10) and r.random() < 0.5:
            return "proses", None
        base = {"servis_berkala": -2.6, "perbaikan": -1.7, "beli_part": -1.5,
                "beli_unit": -0.4, "diagnosis": -1.4}[scen]
        logit = base + 0.09 * min(resp_h, 30)        # makin lambat dibalas, makin sering batal
        p = 1 / (1 + np.exp(-logit))
        if r.random() < p:
            reasons = {"Respon lambat / pindah vendor lain": 0.15 + 0.03 * min(resp_h, 24),
                       "Harga tidak sesuai": 0.30, "Stok tidak tersedia": 0.15,
                       "Kebutuhan dibatalkan pelanggan": 0.20}
            return "batal", wchoice(r, reasons)
        return "selesai", None

    def random_ts(self, month_start):
        r = self.rng
        days = month_start.days_in_month
        while True:
            d = month_start + pd.Timedelta(days=int(r.integers(0, days)))
            dow_w = [1, 1, 1, 1, 0.95, 0.6, 0.15][d.weekday()]
            if r.random() < dow_w:
                break
        hour = int(r.choice(range(24), p=HOUR_P))
        return d + pd.Timedelta(hours=hour, minutes=int(r.integers(0, 60)))

    def new_order(self, cust_id, scen, ts):
        meta, items = self.scenario_lines(scen, cust_id, ts)
        if not items:
            return
        oid = f"ORD-{self.oid:05d}"; self.oid += 1
        resp = self.response_hours(ts)
        status, reason = self.status_for(scen, resp, ts, len(items))
        self.orders.append({
            "order_id": oid, "customer_id": cust_id, "tanggal_order": ts,
            "kanal": wchoice(self.rng, {"WhatsApp": .78, "Telepon": .15, "Datang langsung": .07}),
            "tipe_order": "jasa" if scen in ("servis_berkala", "perbaikan", "diagnosis") else "produk",
            **meta,
            "waktu_respon_jam": resp, "status": status, "alasan_batal": reason,
        })
        for it in items:
            self.add_line(oid, it)


# distribusi jam masuk pesanan (mayoritas jam kerja, ada yang malam)
_h = np.array([.2, .1, .1, .1, .2, .4, .8, 1.5, 3, 4, 4, 3.5, 2.5, 3.5, 3.5, 3, 2.5, 1.8, 1.4, 1.3, 1.2, 1, .7, .4])
HOUR_P = _h / _h.sum()


def month_multiplier(m: pd.Timestamp) -> float:
    t = (m.year - 2025) * 12 + m.month - 1
    growth = 1 + 0.012 * t                                   # tumbuh ~14%/tahun
    season = {(2025, 3): .78, (2025, 4): .85, (2026, 2): .88, (2026, 3): .75,  # Ramadan/Lebaran
              (2025, 12): 1.25, (2025, 11): 1.08, (2026, 11): 1.08,            # maintenance akhir tahun
              (2025, 1): .92, (2026, 1): .95}.get((m.year, m.month), 1.0)
    return growth * season


def build_orders(items, customers, machines, rng):
    g = OrderGen(items, customers, machines, rng)
    size_w = {"kecil": 1.0, "menengah": 2.0, "besar": 3.5}
    months = pd.date_range(START, END, freq="MS")

    # (a) servis berkala terjadwal untuk pelanggan kontrak
    for c in customers[customers.kontrak_servis_berkala].itertuples():
        interval = {"kecil": 6, "menengah": 4, "besar": 3}[c.skala_usaha]
        t = c.aktif_sejak + pd.Timedelta(days=int(rng.integers(0, interval * 30)))
        while t < START:
            t += pd.Timedelta(days=interval * 30)
        while t <= END:
            ts = t.normalize() + pd.Timedelta(hours=int(rng.integers(8, 16)), minutes=int(rng.integers(0, 60)))
            g.new_order(c.customer_id, "servis_berkala", ts)
            t += pd.Timedelta(days=int(interval * 30 + rng.normal(0, 10)))

    # (b) pesanan tidak terjadwal
    base_per_month = 52
    scen_p = {"perbaikan": .40, "beli_part": .43, "beli_unit": .05, "diagnosis": .05, "servis_berkala": .07}
    for m in months:
        n = rng.poisson(base_per_month * month_multiplier(m))
        active = customers[customers.aktif_sejak <= m + pd.offsets.MonthEnd(0)]
        w = active.skala_usaha.map(size_w).values
        for _ in range(n):
            ts = g.random_ts(m)
            if ts > END:
                continue
            c = active.iloc[rng.choice(len(active), p=w / w.sum())]
            if c.aktif_sejak > ts:
                continue
            g.new_order(c.customer_id, wchoice(rng, scen_p), ts)

    orders = pd.DataFrame(g.orders).sort_values("tanggal_order").reset_index(drop=True)
    # nomori ulang order_id berdasarkan urutan waktu
    remap = {old: f"ORD-{i:05d}" for i, old in enumerate(orders.order_id, start=1)}
    orders["order_id"] = orders.order_id.map(remap)
    lines = pd.DataFrame(g.lines)
    lines["order_id"] = lines.order_id.map(remap)
    lines = lines.sort_values(["order_id", "item_id"]).reset_index(drop=True)
    lines.insert(0, "line_id", [f"LN-{i:06d}" for i in range(1, len(lines) + 1)])

    tot = lines.groupby("order_id").subtotal.sum()
    orders["nilai_order"] = orders.order_id.map(tot).astype("int64")
    orders["jumlah_item"] = orders.order_id.map(lines.groupby("order_id").size())
    return orders, lines


# ---------------------------------------------------------------------------
# 4. MAIN
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", default="data")
    a = ap.parse_args()
    rng = np.random.default_rng(SEED)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    items = build_items(Path(a.input), rng)
    customers, machines = build_customers(items, rng)
    orders, lines = build_orders(items, customers, machines, rng)

    # pelanggan yang tidak pernah order tetap disimpan (bisa dianalisis), tandai saja
    customers["pernah_order"] = customers.customer_id.isin(orders.customer_id)

    items.to_csv(out / "items.csv", index=False)
    customers.to_csv(out / "customers.csv", index=False)
    machines.to_csv(out / "machines.csv", index=False)
    orders.to_csv(out / "orders.csv", index=False)
    lines.to_csv(out / "order_items.csv", index=False)
    print(f"items={len(items)} customers={len(customers)} machines={len(machines)} "
          f"orders={len(orders)} order_items={len(lines)}")


if __name__ == "__main__":
    main()
