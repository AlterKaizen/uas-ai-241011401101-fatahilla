import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from fuzzy import (
    BEBAN_MAX, HIMPUNAN_BEBAN, HIMPUNAN_JARAK, JARAK_MAX,
    OUTPUT_MAX, OUTPUT_TSUKAMOTO, derajat, output_mu,
)

WARNA = ["#2E86AB", "#F6AE2D", "#E4572E"]


def _gaya(ax, judul, label_x):
    ax.set_title(judul, fontsize=11, loc="left", fontweight="bold")
    ax.set_xlabel(label_x, fontsize=9)
    ax.set_ylabel("μ", fontsize=9)
    ax.set_ylim(-0.03, 1.12)
    ax.grid(alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=8, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02))


def grafik_input(himpunan, x_max, judul, label_x, nilai=None):
    fig, ax = plt.subplots(figsize=(6, 2.8))
    xs = np.linspace(0, x_max, 600)
    for (nama, d), w in zip(himpunan.items(), WARNA):
        ys = [derajat(x, d) for x in xs]
        ax.plot(xs, ys, color=w, lw=2, label=nama)
        ax.fill_between(xs, ys, color=w, alpha=0.08)
    if nilai is not None:
        ax.axvline(nilai, color="#222", ls="--", lw=1.2)
        for (nama, d), w in zip(himpunan.items(), WARNA):
            mu = derajat(nilai, d)
            if mu > 0:
                ax.plot(nilai, mu, "o", color=w, ms=6)
                ax.annotate(f"{mu:.2f}", (nilai, mu), textcoords="offset points",
                            xytext=(6, 4), fontsize=8, color=w)
    _gaya(ax, judul, label_x)
    fig.tight_layout()
    return fig


def grafik_jarak(nilai=None):
    return grafik_input(HIMPUNAN_JARAK, JARAK_MAX, "Input 1: Jarak Tempuh", "km", nilai)


def grafik_beban(nilai=None):
    return grafik_input(HIMPUNAN_BEBAN, BEBAN_MAX, "Input 2: Tingkat Beban Pemakaian", "skala 0–10", nilai)


def grafik_output(hasil_tsk=None, hasil_sug=None):
    fig, ax = plt.subplots(figsize=(6, 2.8))
    zs = np.linspace(0, OUTPUT_MAX, 600)
    for nama, w in zip(OUTPUT_TSUKAMOTO, WARNA[::-1]):
        ys = [output_mu(z, nama) for z in zs]
        ax.plot(zs, ys, color=w, lw=2, label=nama)
    if hasil_tsk is not None:
        ax.axvline(hasil_tsk, color="#222", ls="--", lw=1.2)
        ax.text(hasil_tsk, 0.5, f" Tsukamoto\n {hasil_tsk:.0f} km", fontsize=8)
    if hasil_sug is not None:
        ax.axvline(hasil_sug, color="#7B2CBF", ls=":", lw=1.5)
        ax.text(hasil_sug, 0.2, f" Sugeno\n {hasil_sug:.0f} km", fontsize=8, color="#7B2CBF")
    _gaya(ax, "Output: Sisa Jarak Aman (Tsukamoto)", "km")
    fig.tight_layout()
    return fig


def grafik_perbandingan(df):
    fig, ax = plt.subplots(figsize=(7, 3))
    x = np.arange(len(df))
    ax.bar(x - 0.2, df["Tsukamoto (km)"], 0.4, label="Tsukamoto", color="#2E86AB")
    ax.bar(x + 0.2, df["Sugeno (km)"], 0.4, label="Sugeno", color="#7B2CBF")
    ax.set_xticks(x, df["Kode"])
    ax.set_ylabel("Sisa jarak aman (km)", fontsize=9)
    ax.axhline(400, color="#E4572E", ls="--", lw=1)
    ax.axhline(1000, color="#F6AE2D", ls="--", lw=1)
    ax.text(len(df) - 0.5, 410, "batas ganti sekarang", fontsize=7, color="#E4572E", ha="right")
    ax.text(len(df) - 0.5, 1010, "batas jadwalkan", fontsize=7, color="#B8860B", ha="right")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    return fig
