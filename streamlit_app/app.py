"""
Dashboard Analisis Data (EDA) — Katalog Digital CV. Mitra Mulia Teknik
Capstone A26-CS121, bagian Data Science.
Rekomendasi produk dan simulasi risiko batal ada di dashboard admin (folder admin-dashboard).

Jalankan dari folder Capstone Project:
    streamlit run streamlit_app/app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "Dataset" / "data"

# palet (urutan tetap) dan warna status
C1, C2 = "#257de0", "#f47230"
GOOD, WARN, CRIT = "#0aac23", "#fbb315", "#dc3c3d"
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

REQUIRED = {
    "orders.csv": ["order_id", "customer_id", "tanggal_order", "skenario", "waktu_respon_jam", "status", "nilai_order"],
    "order_items.csv": ["order_id", "item_id", "qty", "harga_satuan", "subtotal"],
}

st.set_page_config(page_title="Dashboard MMT", page_icon="📊", layout="wide")


def style(fig, height=340, legend=True):
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=10, r=10, t=40, b=10),
                      font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif", size=13),
                      showlegend=legend, legend=dict(orientation="h", y=-0.2), bargap=0.25,
                      hoverlabel=dict(font_size=12))
    fig.update_xaxes(showgrid=False, linecolor="#c2c2c2")
    fig.update_yaxes(gridcolor="#e7e7e7", zeroline=False)
    return fig


def rp(x):
    if x >= 1e9:
        return f"Rp{x / 1e9:,.2f} M"
    return f"Rp{x / 1e6:,.0f} jt"


# ---------------------------------------------------------------------------
# DATA
# ---------------------------------------------------------------------------
@st.cache_data
def load_default():
    return {
        "items": pd.read_csv(DATA / "items.csv"),
        "customers": pd.read_csv(DATA / "customers.csv"),
        "orders": pd.read_csv(DATA / "orders.csv"),
        "order_items": pd.read_csv(DATA / "order_items.csv"),
    }


def validate_upload(name, df):
    missing = [c for c in REQUIRED[name] if c not in df.columns]
    if missing:
        return f"{name}: kolom wajib tidak ada: {', '.join(missing)}"
    if name == "orders.csv":
        if df.order_id.duplicated().any():
            return "orders.csv: order_id ada yang dobel"
        if pd.to_datetime(df.tanggal_order, errors="coerce").isna().any():
            return "orders.csv: ada tanggal_order yang tidak bisa dibaca"
        if not df.status.isin(["selesai", "batal", "proses"]).all():
            return "orders.csv: status hanya boleh selesai / batal / proses"
    return None


def prepare(d):
    items, customers = d["items"], d["customers"]
    o = d["orders"].copy()
    o["tanggal_order"] = pd.to_datetime(o.tanggal_order)
    o = o.merge(customers[["customer_id", "sektor_industri", "kota", "skala_usaha"]], on="customer_id", how="left")
    for c in ["sektor_industri", "kota", "skala_usaha"]:
        o[c] = o[c].fillna("Tidak diketahui")
    o["bulan"] = o.tanggal_order.dt.to_period("M").dt.to_timestamp()
    o["jam_kerja"] = (o.tanggal_order.dt.weekday < 6) & o.tanggal_order.dt.hour.between(8, 16)
    o["kelompok_respon"] = pd.cut(o.waktu_respon_jam, [0, 1, 3, 6, 12, 24, np.inf],
                                  labels=["< 1 jam", "1-3 jam", "3-6 jam", "6-12 jam", "12-24 jam", "> 24 jam"])
    li = d["order_items"].merge(items[["item_id", "nama", "tipe", "kategori_layanan", "subkategori"]],
                                on="item_id", how="left")
    li["nama"] = li.nama.fillna(li.item_id)
    li["kategori_layanan"] = li.kategori_layanan.fillna("Tidak diketahui")
    cat_per_order = (li.groupby("order_id").kategori_layanan
                       .agg(lambda s: s.value_counts().index[0]).rename("kategori_utama"))
    o = o.merge(cat_per_order, on="order_id", how="left")
    return o, li


# ---------------------------------------------------------------------------
# SIDEBAR: sumber data & filter
# ---------------------------------------------------------------------------
st.sidebar.title("Dashboard MMT")
st.sidebar.caption("Katalog Digital CV. Mitra Mulia Teknik")

data = dict(load_default())
with st.sidebar.expander("Perbarui data (upload CSV)"):
    st.caption("Upload `orders.csv` dan `order_items.csv` dengan kolom yang sama seperti data bawaan. "
               "File lain (items, customers) tetap memakai data bawaan.")
    up_o = st.file_uploader("orders.csv", type="csv", key="up_o")
    up_l = st.file_uploader("order_items.csv", type="csv", key="up_l")
    using_upload = False
    if up_o and up_l:
        new = {"orders.csv": pd.read_csv(up_o), "order_items.csv": pd.read_csv(up_l)}
        errors = [e for e in (validate_upload(k, v) for k, v in new.items()) if e]
        if not errors and not new["order_items.csv"].order_id.isin(new["orders.csv"].order_id).all():
            errors.append("order_items.csv berisi order_id yang tidak ada di orders.csv")
        if errors:
            for e in errors:
                st.error(e)
            st.info("Dashboard tetap memakai data bawaan.")
        else:
            data["orders"], data["order_items"] = new["orders.csv"], new["order_items.csv"]
            using_upload = True
            st.success(f"Data baru dipakai: {len(data['orders'])} order.")
    elif up_o or up_l:
        st.warning("Upload kedua file untuk mengganti data.")

orders_all, lines_all = prepare(data)

st.sidebar.subheader("Filter")
dmin, dmax = orders_all.tanggal_order.min().date(), orders_all.tanggal_order.max().date()
periode = st.sidebar.date_input("Periode", (dmin, dmax), min_value=dmin, max_value=dmax)
if isinstance(periode, tuple) and len(periode) == 2:
    d0, d1 = periode
else:
    d0, d1 = dmin, dmax


def multi(label, col):
    opts = sorted(orders_all[col].dropna().unique())
    return st.sidebar.multiselect(label, opts, placeholder="Semua")


f_kat = multi("Kategori layanan", "kategori_utama")
f_sek = multi("Sektor industri", "sektor_industri")
f_kota = multi("Kota", "kota")
f_skala = multi("Skala usaha", "skala_usaha")

mask = orders_all.tanggal_order.dt.date.between(d0, d1)
for col, sel in [("kategori_utama", f_kat), ("sektor_industri", f_sek), ("kota", f_kota), ("skala_usaha", f_skala)]:
    if sel:
        mask &= orders_all[col].isin(sel)
orders = orders_all[mask]
lines = lines_all[lines_all.order_id.isin(orders.order_id)]
closed = orders[orders.status != "proses"]

# ---------------------------------------------------------------------------
# HEADER
# ---------------------------------------------------------------------------
st.title("Dashboard Analisis Permintaan Pelanggan")
if using_upload:
    st.info("Menampilkan data hasil upload.")
else:
    st.warning("**Data contoh (sintetis).** Data pesanan dibuat oleh tim untuk demonstrasi karena UMKM belum "
               "memiliki catatan digital. Angka di dashboard ini **bukan** kondisi bisnis CV. Mitra Mulia Teknik.",
               icon="⚠️")

if orders.empty:
    st.error("Tidak ada data untuk filter yang dipilih. Coba longgarkan filter di sidebar.")
    st.stop()

tabs = st.tabs(["Ringkasan", "Produk & Jasa", "Respon & Pembatalan", "Servis", "Data"])

# ---------------------------------------------------------------------------
# 1. RINGKASAN
# ---------------------------------------------------------------------------
with tabs[0]:
    done = orders[orders.status == "selesai"]
    k = st.columns(5)
    k[0].metric("Total order", f"{len(orders):,}")
    k[1].metric("Order selesai", f"{len(done) / max(len(closed), 1):.0%}",
                help="Persentase order selesai dari order yang sudah berakhir (selesai + batal)")
    k[2].metric("Nilai order selesai", rp(done.nilai_order.sum()))
    k[3].metric("Median waktu respon", f"{orders.waktu_respon_jam.median():.1f} jam")
    k[4].metric("Pelanggan aktif", f"{orders.customer_id.nunique():,}")

    m = orders.groupby("bulan").agg(order=("order_id", "count"),
                                    selesai=("status", lambda s: (s == "selesai").sum())).reset_index()
    fig = go.Figure()
    fig.add_scatter(x=m.bulan, y=m.order, name="Semua order", mode="lines+markers",
                    line=dict(color=C1, width=2), marker=dict(size=8))
    fig.add_scatter(x=m.bulan, y=m.selesai, name="Order selesai", mode="lines+markers",
                    line=dict(color=C2, width=2), marker=dict(size=8))
    fig.update_layout(title="Jumlah order per bulan", hovermode="x unified")
    st.plotly_chart(style(fig), width="stretch")

    c1, c2 = st.columns(2)
    val = done.groupby("bulan").nilai_order.sum().div(1e6).rename("juta").reset_index()
    fig = px.bar(val, x="bulan", y="juta", title="Nilai order selesai per bulan",
                 labels={"bulan": "", "juta": "juta rupiah"}, color_discrete_sequence=[C1])
    fig.update_traces(hovertemplate="%{x|%b %Y}<br>Rp%{y:,.0f} juta<extra></extra>")
    c1.plotly_chart(style(fig, legend=False), width="stretch")

    kat = (lines.groupby("kategori_layanan").order_id.nunique().sort_values()
                .rename("order").reset_index())
    fig = px.bar(kat, x="order", y="kategori_layanan", orientation="h", title="Order per kategori layanan",
                 labels={"kategori_layanan": "", "order": "jumlah order"}, color_discrete_sequence=[C1], text="order")
    c2.plotly_chart(style(fig, legend=False), width="stretch")

# ---------------------------------------------------------------------------
# 2. PRODUK & JASA
# ---------------------------------------------------------------------------
with tabs[1]:
    c1, c2 = st.columns([1, 3])
    n_top = c1.slider("Jumlah item ditampilkan", 5, 30, 15)
    tipe = c1.radio("Tipe", ["Semua", "Produk", "Jasa"], horizontal=False)
    li = lines if tipe == "Semua" else lines[lines.tipe == tipe.lower()]
    top = (li.groupby(["nama", "tipe"]).order_id.nunique().rename("jumlah_order")
             .reset_index().nlargest(n_top, "jumlah_order").sort_values("jumlah_order"))
    fig = px.bar(top, x="jumlah_order", y="nama", color="tipe", orientation="h",
                 title=f"{n_top} item paling sering dipesan", labels={"nama": "", "jumlah_order": "jumlah order"},
                 color_discrete_map={"produk": C1, "jasa": C2},
                 category_orders={"nama": top.nama.tolist()[::-1]})
    c2.plotly_chart(style(fig, height=max(340, 26 * n_top)), width="stretch")

    st.subheader("Item yang sering dipesan bersama")
    st.caption("Lift > 1 berarti dua item dipesan bersama lebih sering daripada kebetulan. "
               "Hanya pasangan yang muncul di minimal 5 order (pada filter saat ini) yang ditampilkan.")
    X = pd.crosstab(lines.order_id, lines.nama).clip(upper=1)
    if len(X) >= 20:
        C = X.T.values @ X.values
        n = np.diag(C); N = len(X); names = X.columns.to_numpy()
        a, b = np.triu_indices(len(names), 1)
        pairs = pd.DataFrame({"item_a": names[a], "item_b": names[b], "order_bersama": C[a, b],
                              "lift": C[a, b] * N / (n[a] * n[b])})
        pairs = pairs[pairs.order_bersama >= 5]
        st.dataframe(pairs.sort_values("lift", ascending=False).head(15).round({"lift": 2}),
                     width="stretch", hide_index=True)
    else:
        st.info("Data terlalu sedikit untuk analisis item yang dipesan bersama.")

# ---------------------------------------------------------------------------
# 3. RESPON & PEMBATALAN
# ---------------------------------------------------------------------------
with tabs[2]:
    k = st.columns(4)
    k[0].metric("Order di luar jam kerja", f"{(~orders.jam_kerja).mean():.0%}")
    k[1].metric("Median respon (jam kerja)", f"{orders[orders.jam_kerja].waktu_respon_jam.median():.1f} jam")
    k[2].metric("Median respon (luar jam kerja)", f"{orders[~orders.jam_kerja].waktu_respon_jam.median():.1f} jam")
    k[3].metric("Tingkat batal", f"{(closed.status == 'batal').mean():.0%}")

    resp = (closed.groupby("kelompok_respon", observed=True)
                  .agg(order=("order_id", "count"), batal=("status", lambda s: (s == "batal").mean()))
                  .reset_index())
    resp["kelompok_respon"] = resp.kelompok_respon.astype(str)
    colors = [GOOD, GOOD, WARN, WARN, CRIT, CRIT][:len(resp)]
    fig = go.Figure(go.Bar(x=resp.kelompok_respon, y=resp.batal, marker_color=colors,
                           text=[f"{v:.0%}" for v in resp.batal], textposition="outside",
                           customdata=resp.order,
                           hovertemplate="%{x}<br>Batal: %{y:.1%}<br>Jumlah order: %{customdata}<extra></extra>"))
    fig.update_layout(title="Tingkat pembatalan berdasarkan lama waktu respon", yaxis_tickformat=".0%",
                      xaxis_title="waktu sampai pesan pertama dibalas")
    st.plotly_chart(style(fig, legend=False), width="stretch")
    st.caption("Hijau: dibalas ≤ 3 jam · Kuning: 3–12 jam · Merah: > 12 jam")

    c1, c2 = st.columns(2)
    jam = orders.assign(jam=orders.tanggal_order.dt.hour).groupby("jam").order_id.count().reindex(range(24), fill_value=0)
    fig = px.bar(x=jam.index, y=jam.values, title="Jam masuk pesanan", labels={"x": "jam", "y": "order"},
                 color_discrete_sequence=[C1])
    fig.add_vrect(x0=7.5, x1=16.5, fillcolor="#e7e7e7", opacity=.5, line_width=0, layer="below",
                  annotation_text="jam kerja", annotation_position="top left")
    c1.plotly_chart(style(fig, legend=False), width="stretch")

    alasan = closed[closed.status == "batal"].alasan_batal.value_counts(normalize=True).sort_values()
    fig = px.bar(x=alasan.values, y=alasan.index, orientation="h", title="Alasan pembatalan",
                 labels={"x": "", "y": ""}, color_discrete_sequence=[C1], text=[f"{v:.0%}" for v in alasan.values])
    fig.update_xaxes(tickformat=".0%")
    c2.plotly_chart(style(fig, legend=False), width="stretch")

# ---------------------------------------------------------------------------
# 4. SERVIS
# ---------------------------------------------------------------------------
with tabs[3]:
    rep = orders[orders.skenario == "perbaikan"]
    if rep.empty:
        st.info("Tidak ada order perbaikan pada filter ini.")
    else:
        k = st.columns(3)
        k[0].metric("Order perbaikan", f"{len(rep):,}")
        k[1].metric("Kerusakan berat (ke bengkel)", f"{(rep.tingkat_kerusakan == 'berat').mean():.0%}")
        k[2].metric("Keluhan terbanyak", rep.jenis_keluhan.value_counts().index[0])

        tab = rep.groupby(["jenis_keluhan", "tingkat_kerusakan"]).size().rename("order").reset_index()
        order_k = rep.jenis_keluhan.value_counts().index.tolist()[::-1]
        fig = px.bar(tab, x="order", y="jenis_keluhan", color="tingkat_kerusakan", orientation="h",
                     category_orders={"jenis_keluhan": order_k, "tingkat_kerusakan": ["ringan", "sedang", "berat"]},
                     color_discrete_map={"ringan": GOOD, "sedang": WARN, "berat": CRIT},
                     title="Keluhan perbaikan dan tingkat kerusakan", labels={"jenis_keluhan": "", "order": "jumlah order"})
        st.plotly_chart(style(fig), width="stretch")

        rm = rep.assign(m=rep.tanggal_order.dt.month)
        oh = rm.groupby("m").jenis_keluhan.apply(lambda s: (s == "Overheat / suhu tinggi").mean()).reindex(range(1, 13))
        fig = go.Figure(go.Bar(x=BULAN, y=oh.values,
                               marker_color=[C2 if i in (7, 8, 9, 10) else "#c2c2c2" for i in range(1, 13)],
                               hovertemplate="%{x}: %{y:.0%}<extra></extra>"))
        fig.update_layout(title="Porsi keluhan overheat per bulan (oranye = musim kemarau)", yaxis_tickformat=".0%")
        st.plotly_chart(style(fig, legend=False), width="stretch")

# ---------------------------------------------------------------------------
# 5. DATA
# ---------------------------------------------------------------------------
with tabs[4]:
    st.write(f"**{len(orders):,} order** dan **{len(lines):,} baris item** sesuai filter.")
    cols = ["order_id", "tanggal_order", "customer_id", "sektor_industri", "kota", "skenario",
            "waktu_respon_jam", "status", "alasan_batal", "nilai_order"]
    st.dataframe(orders[[c for c in cols if c in orders.columns]].sort_values("tanggal_order", ascending=False),
                 hide_index=True, width="stretch", height=360)
    c1, c2 = st.columns(2)
    c1.download_button("Unduh order (sesuai filter)", orders.to_csv(index=False).encode(), "orders_filter.csv", "text/csv")
    c2.download_button("Unduh item order (sesuai filter)", lines.to_csv(index=False).encode(),
                       "order_items_filter.csv", "text/csv")
    with st.expander("Format data untuk upload"):
        st.markdown("Kolom wajib saat upload data baru (lihat `Dataset/README_DATA.md` untuk kamus data lengkap):")
        for name, cols_ in REQUIRED.items():
            st.markdown(f"- `{name}`: " + ", ".join(f"`{c}`" for c in cols_))
