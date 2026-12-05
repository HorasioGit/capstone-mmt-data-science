"""Cek ketepatan data dummy sebelum dipakai (sanity & integrity checks).
Jalankan: python validate_data.py --data data
"""
import argparse
from pathlib import Path

import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    d = Path(ap.parse_args().data)
    items = pd.read_csv(d / "items.csv")
    cust = pd.read_csv(d / "customers.csv", parse_dates=["aktif_sejak"])
    mach = pd.read_csv(d / "machines.csv")
    orders = pd.read_csv(d / "orders.csv", parse_dates=["tanggal_order"])
    lines = pd.read_csv(d / "order_items.csv")

    checks = []

    def check(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    # kunci unik
    for df, k, n in [(items, "item_id", "items"), (cust, "customer_id", "customers"),
                     (mach, "machine_id", "machines"), (orders, "order_id", "orders"),
                     (lines, "line_id", "order_items")]:
        check(f"{n}.{k} unik", df[k].is_unique)
    check("nama item unik", items.nama.is_unique)

    # integritas relasi
    check("order_items.order_id ada di orders", lines.order_id.isin(orders.order_id).all())
    check("order_items.item_id ada di items", lines.item_id.isin(items.item_id).all())
    check("orders.customer_id ada di customers", orders.customer_id.isin(cust.customer_id).all())
    check("orders.machine_id ada di machines", orders.machine_id.isin(mach.machine_id).all())
    check("setiap order punya minimal 1 item", orders.order_id.isin(lines.order_id).all())
    check("tidak ada item duplikat dalam satu order",
          not lines.duplicated(["order_id", "item_id"]).any())
    om = orders.merge(mach[["machine_id", "customer_id"]], on="machine_id", suffixes=("", "_m"))
    check("mesin pada order milik pelanggan yang sama", (om.customer_id == om.customer_id_m).all())

    # nilai wajar
    check("qty >= 1", (lines.qty >= 1).all())
    check("harga_satuan > 0", (lines.harga_satuan > 0).all())
    check("subtotal = qty * harga_satuan", (lines.subtotal == lines.qty * lines.harga_satuan).all())
    tot = lines.groupby("order_id").subtotal.sum()
    check("nilai_order = jumlah subtotal", (orders.set_index("order_id").nilai_order == tot).all())
    dev = lines.merge(items[["item_id", "harga_estimasi"]], on="item_id")
    ratio = dev.harga_satuan / dev.harga_estimasi
    check("harga transaksi dalam +-10% harga estimasi", ratio.between(0.9, 1.1).all(),
          f"min={ratio.min():.3f} max={ratio.max():.3f}")
    check("waktu_respon_jam > 0", (orders.waktu_respon_jam > 0).all())

    # waktu
    check("tanggal order dalam periode 2025-01-01 s.d. 2026-11-30",
          orders.tanggal_order.between("2025-01-01", "2026-11-30 23:59").all())
    oc = orders.merge(cust[["customer_id", "aktif_sejak"]], on="customer_id")
    check("order tidak terjadi sebelum pelanggan aktif", (oc.tanggal_order >= oc.aktif_sejak).all())

    # konsistensi kategori
    check("alasan_batal hanya terisi saat status batal",
          ((orders.status == "batal") == orders.alasan_batal.notna()).all())
    perb = orders[orders.skenario == "perbaikan"]
    check("order perbaikan punya keluhan & tingkat kerusakan",
          perb[["jenis_keluhan", "tingkat_kerusakan"]].notna().all().all())
    check("kerusakan berat dikerjakan di bengkel",
          (perb[perb.tingkat_kerusakan == "berat"].lokasi_pengerjaan == "bengkel").all())
    check("status valid", orders.status.isin(["selesai", "batal", "proses"]).all())

    # kecocokan merek part dengan mesin (part merek spesifik tidak boleh ke mesin merek lain)
    lm = lines.merge(orders[["order_id", "machine_id", "skenario"]], on="order_id") \
              .merge(mach[["machine_id", "merek"]], on="machine_id") \
              .merge(items[["item_id", "subkategori", "merek_kompatibel"]], on="item_id")
    parts = lm[(lm.skenario != "beli_unit") & (lm.subkategori != "UNIT KOMPRESOR")
               & ~lm.merek_kompatibel.str.startswith("UMUM")]
    check("part merek spesifik cocok dengan merek mesin pelanggan",
          (parts.merek_kompatibel == parts.merek).all(),
          f"{(parts.merek_kompatibel != parts.merek).sum()} baris tidak cocok")

    # missing value pada kolom wajib
    for df, cols, n in [(orders, ["order_id", "customer_id", "tanggal_order", "status", "nilai_order"], "orders"),
                        (lines, ["order_id", "item_id", "qty", "harga_satuan"], "order_items"),
                        (items, ["item_id", "nama", "subkategori", "harga_estimasi"], "items")]:
        check(f"{n}: kolom wajib tanpa missing", df[cols].notna().all().all())

    width = max(len(c[0]) for c in checks)
    for name, ok, detail in checks:
        print(f"[{'OK ' if ok else 'GAGAL'}] {name.ljust(width)} {detail}")
    n_fail = sum(not c[1] for c in checks)
    print(f"\n{len(checks) - n_fail}/{len(checks)} cek lolos")
    raise SystemExit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
