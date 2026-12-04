"""Modul inti logika fuzzy: Tsukamoto dan Sugeno orde-nol.

Studi kasus: penentuan sisa jarak aman sebelum ganti oli sepeda motor.
"""

from dataclasses import dataclass

JARAK_MIN, JARAK_MAX = 0.0, 3000.0
BEBAN_MIN, BEBAN_MAX = 0.0, 10.0
OUTPUT_MIN, OUTPUT_MAX = 0.0, 2000.0


def trapesium(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)


def segitiga(x, a, b, c):
    if x <= a or x >= c:
        return 0.0
    if x == b:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


# Himpunan fuzzy input 1: jarak tempuh sejak ganti oli terakhir (km)
HIMPUNAN_JARAK = {
    "Rendah": ("trapesium", (0, 0, 500, 1500)),
    "Sedang": ("segitiga", (500, 1500, 2500)),
    "Tinggi": ("trapesium", (1500, 2500, 3000, 3000)),
}

# Himpunan fuzzy input 2: tingkat beban pemakaian harian (skala 0-10)
HIMPUNAN_BEBAN = {
    "Ringan": ("trapesium", (0, 0, 2, 5)),
    "Sedang": ("segitiga", (2, 5, 8)),
    "Berat": ("trapesium", (5, 8, 10, 10)),
}

# Himpunan fuzzy output: sisa jarak aman sebelum ganti oli (km)
# Tsukamoto mensyaratkan fungsi keanggotaan output yang monoton.
OUTPUT_TSUKAMOTO = {
    "Segera": ("turun", (0, 800)),
    "Normal": ("naik", (400, 1000)),
    "Lama": ("naik", (1000, 2000)),
}

# Konstanta output Sugeno orde-nol (km)
OUTPUT_SUGENO = {
    "Segera": 200.0,
    "Normal": 900.0,
    "Lama": 1700.0,
}

# Basis aturan 3 x 3 = 9 aturan
ATURAN = [
    ("R1", "Rendah", "Ringan", "Lama"),
    ("R2", "Rendah", "Sedang", "Lama"),
    ("R3", "Rendah", "Berat", "Normal"),
    ("R4", "Sedang", "Ringan", "Normal"),
    ("R5", "Sedang", "Sedang", "Normal"),
    ("R6", "Sedang", "Berat", "Segera"),
    ("R7", "Tinggi", "Ringan", "Segera"),
    ("R8", "Tinggi", "Sedang", "Segera"),
    ("R9", "Tinggi", "Berat", "Segera"),
]


def derajat(x, definisi):
    jenis, p = definisi
    return trapesium(x, *p) if jenis == "trapesium" else segitiga(x, *p)


def fuzzifikasi(x, himpunan):
    return {nama: derajat(x, d) for nama, d in himpunan.items()}


def output_mu(z, nama):
    """Derajat keanggotaan z pada himpunan output Tsukamoto (untuk grafik)."""
    arah, (a, b) = OUTPUT_TSUKAMOTO[nama]
    if arah == "naik":
        if z <= a:
            return 0.0
        if z >= b:
            return 1.0
        return (z - a) / (b - a)
    if z <= a:
        return 1.0
    if z >= b:
        return 0.0
    return (b - z) / (b - a)


def z_tsukamoto(alpha, nama):
    """Invers fungsi keanggotaan output monoton: mencari z untuk alpha tertentu."""
    arah, (a, b) = OUTPUT_TSUKAMOTO[nama]
    if arah == "naik":
        return a + alpha * (b - a)
    return b - alpha * (b - a)


@dataclass
class HasilFuzzy:
    jarak: float
    beban: float
    mu_jarak: dict
    mu_beban: dict
    aturan: list
    tsukamoto: float
    sugeno: float


def validasi_input(jarak_teks, beban_teks):
    """Mengembalikan (jarak, beban, daftar_error)."""
    error = []
    jarak = beban = None
    try:
        jarak = float(str(jarak_teks).replace(",", "."))
        if not JARAK_MIN <= jarak <= JARAK_MAX:
            error.append(f"Jarak tempuh harus di antara {JARAK_MIN:.0f} dan {JARAK_MAX:.0f} km.")
    except ValueError:
        error.append("Jarak tempuh harus berupa angka.")
    try:
        beban = float(str(beban_teks).replace(",", "."))
        if not BEBAN_MIN <= beban <= BEBAN_MAX:
            error.append(f"Tingkat beban harus di antara {BEBAN_MIN:.0f} dan {BEBAN_MAX:.0f}.")
    except ValueError:
        error.append("Tingkat beban harus berupa angka.")
    return jarak, beban, error


def hitung(jarak, beban):
    mu_j = fuzzifikasi(jarak, HIMPUNAN_JARAK)
    mu_b = fuzzifikasi(beban, HIMPUNAN_BEBAN)

    aturan = []
    for kode, hj, hb, out in ATURAN:
        alpha = min(mu_j[hj], mu_b[hb])
        z_tsk = z_tsukamoto(alpha, out) if alpha > 0 else 0.0
        aturan.append({
            "Aturan": kode,
            "Jarak": hj,
            "Beban": hb,
            "Output": out,
            "α (MIN)": alpha,
            "z Tsukamoto": z_tsk,
            "z Sugeno": OUTPUT_SUGENO[out],
            "Aktif": alpha > 0,
        })

    total_alpha = sum(r["α (MIN)"] for r in aturan)
    if total_alpha == 0:
        tsk = sug = 0.0
    else:
        tsk = sum(r["α (MIN)"] * r["z Tsukamoto"] for r in aturan) / total_alpha
        sug = sum(r["α (MIN)"] * r["z Sugeno"] for r in aturan) / total_alpha

    return HasilFuzzy(jarak, beban, mu_j, mu_b, aturan, round(tsk, 2), round(sug, 2))


def rekomendasi(sisa_km):
    if sisa_km < 400:
        return "Ganti Oli Sekarang"
    if sisa_km <= 1000:
        return "Jadwalkan Ganti Oli"
    return "Oli Masih Aman"
