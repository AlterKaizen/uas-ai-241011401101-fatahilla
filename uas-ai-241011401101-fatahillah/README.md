# FuzzOli — Sistem Pendukung Keputusan Interval Ganti Oli Motor

Proyek UAS Kecerdasan Buatan, Kategori **C. Intelligent Decision Support**.
Aplikasi memperkirakan **sisa jarak aman sebelum ganti oli** sepeda motor menggunakan
**Fuzzy Tsukamoto** dan **Fuzzy Sugeno orde-nol**, lalu membandingkan hasil kedua metode.

- Nama: Fatahillah Al Fakhir
- NIM: 241011401101
- Kelas: 05TPLP028
- Program Studi: Teknik Informatika, Universitas Pamulang

## Fitur

| Fitur minimum (lembar tugas) | Implementasi |
|---|---|
| Beranda / petunjuk penggunaan | Tab **Beranda**: deskripsi, cara penggunaan, panduan skala beban |
| Form masukan + validasi | Tab **Konsultasi**: input teks, ditolak jika bukan angka atau di luar rentang |
| Modul inti AI | `fuzzy.py`: fuzzifikasi, inferensi MIN, defuzzifikasi Tsukamoto & Sugeno |
| Hasil + penjelasan pendukung | Grafik fungsi keanggotaan, tabel aturan aktif (α), rumus defuzzifikasi berisi angka |
| Menjalankan ulang proses | Tombol **Reset**, riwayat konsultasi, unduh CSV |
| ≥ 5 skenario pengujian | Tab **Pengujian**: 8 skenario otomatis, status sesuai/tidak, akurasi, grafik perbandingan, analisis |

## Spesifikasi Fuzzy

| Variabel | Himpunan | Fungsi | Parameter |
|---|---|---|---|
| Jarak tempuh (0–3000 km) | Rendah | Trapesium | 0, 0, 500, 1500 |
| | Sedang | Segitiga | 500, 1500, 2500 |
| | Tinggi | Trapesium | 1500, 2500, 3000, 3000 |
| Tingkat beban (0–10) | Ringan | Trapesium | 0, 0, 2, 5 |
| | Sedang | Segitiga | 2, 5, 8 |
| | Berat | Trapesium | 5, 8, 10, 10 |
| Output: sisa jarak (0–2000 km) | Segera | Turun (Tsukamoto) / 200 km (Sugeno) | 0–800 |
| | Normal | Naik (Tsukamoto) / 900 km (Sugeno) | 400–1000 |
| | Lama | Naik (Tsukamoto) / 1700 km (Sugeno) | 1000–2000 |

**Basis aturan (9 aturan)**

| Jarak \ Beban | Ringan | Sedang | Berat |
|---|---|---|---|
| Rendah | Lama (R1) | Lama (R2) | Normal (R3) |
| Sedang | Normal (R4) | Normal (R5) | Segera (R6) |
| Tinggi | Segera (R7) | Segera (R8) | Segera (R9) |

**Kategori rekomendasi:** < 400 km = Ganti Oli Sekarang · 400–1000 km = Jadwalkan Ganti Oli · > 1000 km = Oli Masih Aman.

## Alur Sistem

```mermaid
flowchart LR
    A[Input jarak & beban] --> B{Valid?}
    B -- Tidak --> E[Pesan kesalahan]
    B -- Ya --> C[Fuzzifikasi]
    C --> D[Inferensi 9 aturan<br/>operator MIN]
    D --> F[Defuzzifikasi Tsukamoto]
    D --> G[Defuzzifikasi Sugeno]
    F --> H[Rekomendasi & perbandingan]
    G --> H
```

## Struktur Folder

```
uas-ai-241011401101-fatahillah/
├── app.py                 # antarmuka Streamlit
├── fuzzy.py               # modul inti logika fuzzy
├── grafik.py              # grafik fungsi keanggotaan & perbandingan
├── test_fuzzy.py          # unit test (termasuk cek hitungan manual)
├── data/skenario_uji.csv  # skenario pengujian
├── docs/                  # flowchart & tangkapan layar
├── requirements.txt
└── .streamlit/config.toml # tema tampilan
```

## Cara Menjalankan

1. Pasang Python 3.10 atau lebih baru.
2. Pasang dependensi:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```bash
   streamlit run app.py
   ```
4. Buka `http://localhost:8501` di browser.

Menjalankan unit test:

```bash
python -m unittest test_fuzzy
```

## Contoh Input

| Jarak (km) | Beban | Tsukamoto | Sugeno |
|---|---|---|---|
| 300 | 2 | 2000 km · Oli Masih Aman | 1700 km · Oli Masih Aman |
| 800 | 9 | 742 km · Jadwalkan Ganti Oli | 690 km · Jadwalkan Ganti Oli |
| 2800 | 9 | 0 km · Ganti Oli Sekarang | 200 km · Ganti Oli Sekarang |

## Keterbatasan

Batas himpunan dan konstanta output disusun dari panduan umum interval ganti oli motor harian
(±2000–3000 km), bukan dari data servis riil. Tingkat beban bersifat subjektif.
Aplikasi ini merupakan prototipe akademik dan tidak menggantikan buku manual kendaraan.
