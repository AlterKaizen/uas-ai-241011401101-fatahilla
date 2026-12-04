from pathlib import Path

import pandas as pd
import streamlit as st

from fuzzy import (
    ATURAN, HIMPUNAN_BEBAN, HIMPUNAN_JARAK, OUTPUT_SUGENO, OUTPUT_TSUKAMOTO,
    hitung, rekomendasi, validasi_input,
)
from grafik import grafik_beban, grafik_jarak, grafik_output, grafik_perbandingan

st.set_page_config(page_title="FuzzOli – Interval Ganti Oli", page_icon="🛵", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; max-width: 1150px;}
    .kartu {border-radius: 12px; padding: 18px 20px; border: 1px solid rgba(128,128,128,.25);}
    .kartu h4 {margin: 0 0 4px 0; font-size: 0.95rem; opacity: .75;}
    .kartu .angka {font-size: 2rem; font-weight: 700;}
    .label {display:inline-block; padding: 3px 10px; border-radius: 999px; font-size: .85rem;
            font-weight: 600; color: white; margin-top: 6px;}
    .aman {background:#2A9D8F;} .jadwal {background:#E9A23B;} .sekarang {background:#E4572E;}
    </style>
    """,
    unsafe_allow_html=True,
)

KELAS_LABEL = {
    "Oli Masih Aman": "aman",
    "Jadwalkan Ganti Oli": "jadwal",
    "Ganti Oli Sekarang": "sekarang",
}

if "riwayat" not in st.session_state:
    st.session_state.riwayat = []


def kartu(judul, nilai, catatan):
    label = rekomendasi(nilai)
    st.markdown(
        f"""<div class="kartu"><h4>{judul}</h4>
        <div class="angka">{nilai:,.0f} km</div>
        <span class="label {KELAS_LABEL[label]}">{label}</span>
        <div style="font-size:.8rem;opacity:.7;margin-top:8px">{catatan}</div></div>""",
        unsafe_allow_html=True,
    )


def reset_form():
    st.session_state.jarak = ""
    st.session_state.beban = ""
    st.session_state.pop("hasil", None)


def fmt(x):
    return f"{x:.4g}"


st.title("🛵 FuzzOli")
st.caption("Sistem Pendukung Keputusan Interval Ganti Oli Motor — Fuzzy Tsukamoto & Sugeno")

tab_beranda, tab_konsul, tab_uji, tab_aturan = st.tabs(
    ["🏠 Beranda", "🧮 Konsultasi", "🧪 Pengujian", "📘 Basis Aturan"]
)

# ---------------------------------------------------------------- BERANDA
with tab_beranda:
    kiri, kanan = st.columns([3, 2], gap="large")
    with kiri:
        st.subheader("Tentang Aplikasi")
        st.write(
            "Pemilik motor sering lupa kapan harus ganti oli. Patokan kilometer saja kurang tepat "
            "karena motor yang sering macet atau membawa beban berat membuat oli lebih cepat rusak. "
            "FuzzOli memperkirakan **sisa jarak aman sebelum ganti oli** berdasarkan dua faktor, "
            "lalu membandingkan hasil metode **Fuzzy Tsukamoto** dan **Fuzzy Sugeno**."
        )
        st.subheader("Cara Penggunaan")
        st.markdown(
            """
            1. Buka tab **Konsultasi**.
            2. Isi **jarak tempuh** sejak ganti oli terakhir (0–3000 km).
            3. Isi **tingkat beban pemakaian** (0–10) sesuai panduan di samping.
            4. Klik **Hitung**. Hasil, grafik, aturan aktif, dan perhitungan akan tampil.
            5. Klik **Reset** untuk mencoba skenario lain. Semua hasil tersimpan di riwayat.
            6. Tab **Pengujian** berisi skenario uji otomatis beserta analisisnya.
            """
        )
    with kanan:
        st.subheader("Panduan Tingkat Beban")
        st.table(pd.DataFrame({
            "Skala": ["0–2", "3–4", "5–6", "7–8", "9–10"],
            "Kondisi": [
                "Jalan lancar, jarak dekat, sendirian",
                "Sesekali macet, jarak sedang",
                "Macet setiap hari / sering berboncengan",
                "Macet parah, boncengan, jarak jauh",
                "Ojek/kurir, muatan berat, stop-and-go terus",
            ],
        }).set_index("Skala"))
        st.info("Kategori hasil: **< 400 km** ganti sekarang, **400–1000 km** jadwalkan, **> 1000 km** masih aman.")

# ---------------------------------------------------------------- KONSULTASI
with tab_konsul:
    with st.form("form_input", border=True):
        c1, c2 = st.columns(2)
        c1.text_input("Jarak tempuh sejak ganti oli terakhir (km)", key="jarak", placeholder="contoh: 1800")
        c2.text_input("Tingkat beban pemakaian harian (0–10)", key="beban", placeholder="contoh: 6")
        b1, b2, _ = st.columns([1, 1, 5])
        tombol_hitung = b1.form_submit_button("Hitung", type="primary", use_container_width=True)
        b2.form_submit_button("Reset", on_click=reset_form, use_container_width=True)

    if tombol_hitung:
        jarak, beban, error = validasi_input(st.session_state.jarak, st.session_state.beban)
        if error:
            st.session_state.pop("hasil", None)
            for e in error:
                st.error(e)
        else:
            h = hitung(jarak, beban)
            st.session_state.hasil = h
            st.session_state.riwayat.append({
                "Jarak (km)": jarak, "Beban": beban,
                "Tsukamoto (km)": h.tsukamoto, "Rekomendasi Tsukamoto": rekomendasi(h.tsukamoto),
                "Sugeno (km)": h.sugeno, "Rekomendasi Sugeno": rekomendasi(h.sugeno),
            })

    h = st.session_state.get("hasil")
    if h is None:
        st.info("Masukkan data lalu klik **Hitung** untuk melihat hasil.")
    else:
        k1, k2 = st.columns(2)
        with k1:
            kartu("Fuzzy Tsukamoto", h.tsukamoto, "Rata-rata terbobot nilai z dari fungsi output monoton")
        with k2:
            kartu("Fuzzy Sugeno", h.sugeno, "Rata-rata terbobot konstanta output tiap aturan")
        selisih = abs(h.tsukamoto - h.sugeno)
        st.caption(f"Selisih kedua metode: **{selisih:,.0f} km**"
                   + ("  ·  rekomendasi kedua metode **sama**." if rekomendasi(h.tsukamoto) == rekomendasi(h.sugeno)
                      else "  ·  rekomendasi kedua metode **berbeda**, lihat analisis di tab Pengujian."))

        st.markdown("#### Langkah 1 — Fuzzifikasi")
        g1, g2 = st.columns(2)
        g1.pyplot(grafik_jarak(h.jarak))
        g2.pyplot(grafik_beban(h.beban))
        t1, t2 = st.columns(2)
        t1.dataframe(pd.DataFrame([{k: round(v, 4) for k, v in h.mu_jarak.items()}], index=[f"μ Jarak ({h.jarak:g} km)"]),
                     use_container_width=True)
        t2.dataframe(pd.DataFrame([{k: round(v, 4) for k, v in h.mu_beban.items()}], index=[f"μ Beban ({h.beban:g})"]),
                     use_container_width=True)

        st.markdown("#### Langkah 2 — Inferensi (operator MIN)")
        df_aturan = pd.DataFrame(h.aturan)
        df_tampil = df_aturan.copy()
        df_tampil["α (MIN)"] = df_tampil["α (MIN)"].round(4)
        df_tampil["z Tsukamoto"] = df_tampil["z Tsukamoto"].round(2)
        df_tampil["Aktif"] = df_tampil["Aktif"].map({True: "✅", False: "—"})
        st.dataframe(
            df_tampil.style.format({"α (MIN)": "{:.4f}", "z Tsukamoto": "{:.2f}", "z Sugeno": "{:.0f}"}).apply(
                lambda r: ["background-color: rgba(42,157,143,.15)" if r["Aktif"] == "✅" else "" for _ in r], axis=1),
            hide_index=True, use_container_width=True,
        )

        st.markdown("#### Langkah 3 — Defuzzifikasi")
        aktif = [r for r in h.aturan if r["Aktif"]]
        sum_a = sum(r["α (MIN)"] for r in aktif)
        pembilang_t = " + ".join(f"({fmt(r['α (MIN)'])}×{fmt(r['z Tsukamoto'])})" for r in aktif)
        pembilang_s = " + ".join(f"({fmt(r['α (MIN)'])}×{fmt(r['z Sugeno'])})" for r in aktif)
        penyebut = " + ".join(fmt(r["α (MIN)"]) for r in aktif)
        d1, d2 = st.columns([3, 2])
        with d1:
            st.markdown("**Tsukamoto**  —  z* = Σ(αᵢ·zᵢ) / Σαᵢ")
            st.code(f"z* = [{pembilang_t}] / [{penyebut}]\n   = {h.tsukamoto:,.2f} km", language=None)
            st.markdown("**Sugeno**  —  z* = Σ(αᵢ·kᵢ) / Σαᵢ")
            st.code(f"z* = [{pembilang_s}] / [{penyebut}]\n   = {h.sugeno:,.2f} km", language=None)
            st.caption(f"Σα = {sum_a:.4f}")
        with d2:
            st.pyplot(grafik_output(h.tsukamoto, h.sugeno))

    if st.session_state.riwayat:
        st.markdown("#### Riwayat Konsultasi")
        df_r = pd.DataFrame(st.session_state.riwayat)
        df_r.index = range(1, len(df_r) + 1)
        st.dataframe(df_r, use_container_width=True)
        r1, r2, _ = st.columns([1.3, 1.3, 4])
        r1.download_button("Unduh CSV", df_r.to_csv(index_label="No").encode(), "riwayat_konsultasi.csv",
                           use_container_width=True)
        if r2.button("Hapus Riwayat", use_container_width=True):
            st.session_state.riwayat = []
            st.rerun()

# ---------------------------------------------------------------- PENGUJIAN
with tab_uji:
    st.subheader("Hasil Pengujian Skenario")
    st.write("Setiap skenario dijalankan langsung oleh modul fuzzy. Hasil dinyatakan **Sesuai** jika "
             "kategori rekomendasi sama dengan hasil yang diharapkan.")

    skenario = pd.read_csv(Path(__file__).parent / "data" / "skenario_uji.csv", dtype=str)
    baris, valid = [], []
    for _, s in skenario.iterrows():
        jarak, beban, error = validasi_input(s.jarak, s.beban)
        if error:
            aktual = f"Ditolak ({len(error)} pesan error)"
            status = "✅" if s.harapan.startswith("Pesan") else "❌"
            baris.append({"Kode": s.kode, "Jarak": s.jarak, "Beban": s.beban, "Keterangan": s.keterangan,
                          "Harapan": s.harapan, "Tsukamoto": aktual, "✓T": status,
                          "Sugeno": aktual, "✓S": status})
            continue
        h = hitung(jarak, beban)
        rt, rs = rekomendasi(h.tsukamoto), rekomendasi(h.sugeno)
        baris.append({
            "Kode": s.kode, "Jarak": s.jarak, "Beban": s.beban, "Keterangan": s.keterangan, "Harapan": s.harapan,
            "Tsukamoto": f"{h.tsukamoto:,.0f} km · {rt}", "✓T": "✅" if rt == s.harapan else "❌",
            "Sugeno": f"{h.sugeno:,.0f} km · {rs}", "✓S": "✅" if rs == s.harapan else "❌",
        })
        valid.append({"Kode": s.kode, "Tsukamoto (km)": h.tsukamoto, "Sugeno (km)": h.sugeno})

    df_uji = pd.DataFrame(baris)
    df_uji = df_uji[[c for c in df_uji.columns if c != "Keterangan"] + ["Keterangan"]]
    st.dataframe(df_uji, hide_index=True, use_container_width=True, column_config={
        "Kode": st.column_config.TextColumn(width=45), "Jarak": st.column_config.TextColumn(width=55),
        "Beban": st.column_config.TextColumn(width=55), "✓T": st.column_config.TextColumn(width=40),
        "✓S": st.column_config.TextColumn(width=40)})
    st.caption("✓T / ✓S = kesesuaian hasil Tsukamoto / Sugeno dengan hasil yang diharapkan.")

    n = len(df_uji)
    ok_t = (df_uji["✓T"] == "✅").sum()
    ok_s = (df_uji["✓S"] == "✅").sum()
    m1, m2, m3 = st.columns(3)
    m1.metric("Jumlah skenario", n)
    m2.metric("Akurasi Tsukamoto", f"{ok_t / n:.0%}", f"{ok_t} dari {n} sesuai", delta_color="off")
    m3.metric("Akurasi Sugeno", f"{ok_s / n:.0%}", f"{ok_s} dari {n} sesuai", delta_color="off")

    st.markdown("#### Perbandingan Output Kedua Metode")
    df_v = pd.DataFrame(valid)
    p1, p2 = st.columns([3, 2])
    p1.pyplot(grafik_perbandingan(df_v))
    df_v["Selisih (km)"] = (df_v["Tsukamoto (km)"] - df_v["Sugeno (km)"]).abs().round(2)
    p2.dataframe(df_v, hide_index=True, use_container_width=True)
    st.caption(f"Rata-rata selisih: {df_v['Selisih (km)'].mean():,.1f} km")

    st.markdown("#### Analisis")
    st.markdown(
        """
        - **S1–S5:** kedua metode memberi rekomendasi yang sama dan sesuai harapan, termasuk kondisi ekstrem
          (S1 dan S5) dan kondisi titik tengah (S3).
        - **S6 (2000 km, beban 7):** Tsukamoto sesuai, Sugeno menyarankan ganti sekarang. Konstanta Sugeno
          untuk himpunan *Segera* bernilai tetap (200 km), sehingga ketika aturan *Segera* dominan, hasil
          Sugeno lebih konservatif.
        - **S7 (2200 km, beban 1):** Sugeno sesuai, Tsukamoto menyarankan ganti sekarang. Pada Tsukamoto,
          nilai z ikut mengecil seiring α naik pada himpunan *Segera* yang menurun, sehingga hasil terdorong
          lebih rendah.
        - **S8:** input bukan angka dan di luar rentang berhasil ditolak oleh validasi sebelum diproses.
        - **Keterbatasan:** batas himpunan dan konstanta output ditentukan dari panduan umum interval ganti oli
          (±2000–3000 km untuk motor harian), bukan dari data servis riil. Tingkat beban juga bersifat
          subjektif. Hasil bersifat prototipe akademik dan bukan pengganti buku manual kendaraan.
        """
    )
    st.download_button("Unduh Tabel Pengujian (CSV)", df_uji.to_csv(index=False).encode(), "hasil_pengujian.csv")

# ---------------------------------------------------------------- BASIS ATURAN
with tab_aturan:
    st.subheader("Alur Sistem")
    st.markdown(
        "**Input** (jarak, beban) → **Validasi** → **Fuzzifikasi** (derajat keanggotaan) → "
        "**Inferensi** (9 aturan, operator MIN) → **Defuzzifikasi** (Tsukamoto & Sugeno) → "
        "**Rekomendasi**"
    )
    a1, a2, a3 = st.columns(3)
    a1.pyplot(grafik_jarak())
    a2.pyplot(grafik_beban())
    a3.pyplot(grafik_output())

    def tabel_himpunan(h, satuan):
        return pd.DataFrame([{"Himpunan": k, "Fungsi": v[0].capitalize(), f"Parameter ({satuan})": str(v[1])}
                             for k, v in h.items()])

    st.markdown("#### Himpunan Fuzzy")
    h1, h2, h3 = st.columns(3)
    h1.caption("Jarak Tempuh")
    h1.dataframe(tabel_himpunan(HIMPUNAN_JARAK, "km"), hide_index=True, use_container_width=True)
    h2.caption("Tingkat Beban")
    h2.dataframe(tabel_himpunan(HIMPUNAN_BEBAN, "0–10"), hide_index=True, use_container_width=True)
    h3.caption("Output")
    h3.dataframe(pd.DataFrame([{"Himpunan": k, "Tsukamoto": f"{v[0]} {v[1]}", "Sugeno (km)": OUTPUT_SUGENO[k]}
                               for k, v in OUTPUT_TSUKAMOTO.items()]), hide_index=True, use_container_width=True)

    st.markdown("#### Basis Aturan (9 Aturan)")
    st.dataframe(pd.DataFrame(
        [{"Kode": k, "Aturan": f"IF Jarak {j} AND Beban {b} THEN Sisa Jarak {o}"} for k, j, b, o in ATURAN]),
        hide_index=True, use_container_width=True)
    st.markdown("#### Matriks Aturan")
    matriks = pd.DataFrame(index=list(HIMPUNAN_JARAK), columns=list(HIMPUNAN_BEBAN))
    for _, j, b, o in ATURAN:
        matriks.loc[j, b] = o
    matriks.index.name = "Jarak \\ Beban"
    st.table(matriks)
